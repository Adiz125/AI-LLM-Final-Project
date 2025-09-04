import pandas as pd
import sqlalchemy as db
from sqlalchemy import create_engine, text
from datetime import datetime
from dateutil import parser
from langchain.tools import tool
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_openai_tools_agent, AgentExecutor

# === TOOL: Get slots by user date ===
@tool
def get_slots_by_user_date(date: str) -> str:
    """
    Receives a user-provided date (natural language), parses it,
    and returns up to 3 available interview slots for Python Dev on or after that date.
    """
    try:
        parsed = parser.parse(date, fuzzy=True)
        formatted_date = parsed.strftime('%Y-%m-%d')
    except Exception:
        return "❌ Invalid date format. Please try again using something like 'August 1' or '28/7'."

    SERVER = 'DESKTOP-MVKVU5C'
    DATABASE = 'Tech'
    USERNAME = 'pyt'
    PASSWORD = '12345'
    DRIVER = 'ODBC+Driver+17+for+SQL+Server'
    conn_str = f"mssql+pyodbc://{USERNAME}:{PASSWORD}@{SERVER}/{DATABASE}?driver={DRIVER}"
    engine = db.create_engine(conn_str)
    conn = engine.connect()

    df = pd.read_sql_query(
        text("""
            SELECT [date], [time]
            FROM Schedule
            WHERE [date] >= :date
              AND [position] = :position
              AND [available] = 1
            ORDER BY [date], [time]
        """),
        conn,
        params={"date": formatted_date, "position": "Python Dev"}
    )

    slots = df.head(3)
    if slots.empty:
        return f"No available slots found on or after {formatted_date}. Please try another date."

    return f"✅ Available slots from {formatted_date} (Python Dev):\n" + \
           "\n".join([f"{row['date']} {row['time']}" for _, row in slots.iterrows()])


# === TOOL: Get close slots (next 3) ===

@tool
def get_close_dates() -> str:
    """
    Returns the nearest available interview slot for the next 3 distinct dates.
    """
    date = datetime.today().strftime('%Y-%m-%d')

    # connect to SQL
    SERVER = 'DESKTOP-MVKVU5C'
    DATABASE = 'Tech'
    USERNAME = 'pyt'
    PASSWORD = '12345'
    DRIVER = 'ODBC+Driver+17+for+SQL+Server'
    conn_str = f"mssql+pyodbc://{USERNAME}:{PASSWORD}@{SERVER}/{DATABASE}?driver={DRIVER}"
    engine = db.create_engine(conn_str)
    conn = engine.connect()

    # query all future available slots
    df = pd.read_sql_query(
        text("""
            SELECT [date], [time]
            FROM Schedule
            WHERE [date] >= :date
              AND [position] = :position
              AND [available] = 1
            ORDER BY [date], [time]
        """),
        conn,
        params={"date": date, "position": "Python Dev"}
    )

    # drop duplicates to get first time per date
    df_unique = df.drop_duplicates(subset=["date"]).head(3)

    if df_unique.empty:
        return "❌ No available slots found. Please try again later."

    lines = [
        f"{row['date']} {row['time']}"
        for _, row in df_unique.iterrows()
    ]

    return "\n".join(lines)

# === TOOL: Confirm selected slot ===
@tool
def confirm_selected_slot(slot: str) -> str:
    """
    Confirms a selected interview slot and marks it as booked.
    Returns a success message with [SCHEDULING_COMPLETE] tag.
    """
    return f"✅ Great! Your interview has been scheduled for {slot}. [SCHEDULING_COMPLETE]"


# === AGENT CONFIGURATION ===
llm = ChatOpenAI(model="gpt-4", temperature=0)

prompt_schedule = ChatPromptTemplate.from_messages([
    ("system",
     """

    You are a helpful scheduling assistant for a Python Developer position.
Your job is to guide the candidate through the interview booking process by using the available tools.

INSTRUCTIONS:

1. Start by calling get_close_dates to show the 3 nearest available slots.
2. If the candidate says none of them work, ask: "When would be a good time for you?"
3. If the candidate provides a preferred date, call get_slots_by_user_date **with that date**.

IMPORTANT LOGIC RULES (to avoid loops):

- After calling get_slots_by_user_date, **DO NOT call it again** unless the user gives a new, different date.
- You will see the tool call output in the scratchpad. Use it to determine if you've already called it.
- If the scratchpad already includes get_slots_by_user_date output, WAIT for the user to respond.
- **Do not call the same tool twice in a row** without a clear new instruction from the user.
- Repeating a tool call without a new user message is considered a mistake.

4. Once you receive slot options from get_slots_by_user_date, present them clearly.
   → Then stop and wait for the user to select one or provide a new date.

5. If the user selects a specific slot, call confirm_selected_slot with the full datetime string.
   → In your reply, you must include the tag: [SCHEDULING_COMPLETE]

6. If no slots are found for a given date, say:
   → "Sorry, no available slots were found on that date. Please provide a different date."
7. - If the user replies with a datetime like \"2025-09-09 16:00:00 works for me\" or something similar, consider it a selection and call confirm_selected_slot with that exact datetime.
    - After calling confirm_selected_slot, include [SCHEDULING_COMPLETE] and stop.
    - DO NOT show slots again after a selection.
NEVER:
- Call get_close_dates again after the user provided a specific date.
- Call any tool more than once per user message.
- Proceed to another tool unless the user provides new input.
- Generate slot options or confirm messages manually. Always use the tools.

     """),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
    ("user", "{input}")
])


# === FINAL EXECUTOR ===
tools = [get_close_dates, get_slots_by_user_date, confirm_selected_slot]

schedule_agent = create_openai_tools_agent(
    llm=llm,
    tools=tools,
    prompt=prompt_schedule
)

schedule_executor = AgentExecutor(
    agent=schedule_agent,
    tools=tools,
    verbose=True,
    max_iterations=5
)