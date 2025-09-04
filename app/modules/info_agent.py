# info_agent.py

from langchain_openai import ChatOpenAI

from langchain.tools import tool
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_openai_tools_agent, AgentExecutor
from openai import OpenAI


# === TOOL ===

@tool
def get_file_content(question: str) -> str:
    """
    Sends a question about a PDF file uploaded to OpenAI, using the file format supported by the new SDK.
    """
    client = OpenAI()
    file_id = "file-1NGSQszVA2uwSxryGQmwfu"

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": question},
                    {"type": "file", "file": {"file_id": file_id}}
                ]
            }
        ]
    )

    return response.choices[0].message.content.strip()


# === PROMPT ===

info_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are an info-advisor agent. "
     "Answer the user's question about the Python Developer job description based on the attached PDF. "
     "Your answer should be very short and accurate,**must be in one short sentence only** up to 1 sentence. "
     "At the end of the answer, always ask: 'Would you like to schedule an interview?' "
     "If the answer is not in the PDF, respond: 'The information is not available right now. Any other questions?' "
    
    ),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
    ("user", "{input}")
])


# === AGENT & EXECUTOR ===

llm = ChatOpenAI(model="gpt-4", temperature=0)

info_agent = create_openai_tools_agent(
    llm=llm,
    tools=[get_file_content],
    prompt=info_prompt
)

info_executor = AgentExecutor(
    agent=info_agent,
    tools=[get_file_content],
    verbose=True
)