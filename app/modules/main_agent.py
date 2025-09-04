# main_agent.py


from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI

from .chat_store import store

from langchain_community.chat_message_histories import ChatMessageHistory
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain_core.runnables.history import RunnableWithMessageHistory

# LLM definition
llm = ChatOpenAI(model="gpt-4o", temperature=0)



import os

prompt_path = os.path.join(os.path.dirname(__file__), "project_main_promt.txt")
with open(prompt_path, "r", encoding="utf-8") as f:
    system_instructions = f.read()
    print("📄 Loaded prompt:", system_instructions[:100])




# Prompt definition
main_prompt = ChatPromptTemplate.from_messages([
    ("system", system_instructions),
    MessagesPlaceholder(variable_name="history"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
    ("user", "{input}")
])




#from .schedual_agent import get_close_dates, get_slots_by_user_date
from .info_agent import get_file_content
#from .schedule_agent import get_close_dates, get_slots_by_user_date



tools = []

# 🧠 יצירת הסוכן וה־Executor
main_agent = create_openai_tools_agent(
    llm=llm,
    tools=tools,
    prompt=main_prompt
)

main_executor = AgentExecutor(
    agent=main_agent,
    tools=tools,
    verbose=True
)

# 🧠 זיכרון שיחה לפי session_id
store = {}
def get_history(session_id):
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]

# 🎯 עטיפת הסוכן בזיכרון
main_agent_with_memory = RunnableWithMessageHistory(
    main_executor,
    get_session_history=get_history,
    input_messages_key="input",
    history_messages_key="history",
    configurable={"session_id": True}
)