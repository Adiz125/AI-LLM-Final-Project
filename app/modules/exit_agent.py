# exit_monitor.py

from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain.chains import LLMChain
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from .chat_store import store

# === GLOBAL STORE ===
#store = {}  # Session-wise message history

# === LLM: Fine-tuned Exit Monitoring Model ===
llm = ChatOpenAI(model="ft:gpt-3.5-turbo-0125:personal::Bqz7cBOB", temperature=0)

# === PROMPT: Only uses conversation history ===
exit_prompt = ChatPromptTemplate.from_messages([
    ("system", 
    "You are a conversation flow control agent named the Exit Agent. "
     "Your only job is to decide if the conversation should end.\n"
     "You receive the full conversation history and the current user message.\n\n"
     "Return ONLY:\n"
     "• [EXIT_INTENT] — if the conversation should end.\n"
     "• an empty string — if it should continue.\n\n"
     "Rules for returning [EXIT_INTENT]:\n"
     "• The user explicitly confirmed a meeting date and time.\n"
     "• The user expressed disinterest or wants to end the conversation (e.g., 'i dont want this job', 'bye').\n"
     "• The user is being rude or using inappropriate language.\n\n"
     "Rules for returning an empty string:\n"
     "• The user is still scheduling or just asking for information.\n"
     "• The user provided a date for scheduling but did not confirm it.\n"
     "• The user's intent is not clearly to exit the conversation."
    ),
    MessagesPlaceholder(variable_name="chat_history")
])

print('exit is ruuning')
# === LLMChain (NOT an Agent) ===
exit_chain = exit_prompt | llm

# === GET MEMORY FUNCTION ===
def get_history(session_id: str) -> ChatMessageHistory:
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    else:
        print(f"\n🔁 printing from exit agen: {session_id}")
        for msg in store[session_id].messages:
            role = "🧑 USER" if msg.type == "human" else "🤖 ASSISTANT"
            print(f"{role}: {msg.content}")
    return store[session_id]

# === WRAP WITH MEMORY ===
exit_chain_with_memory = RunnableWithMessageHistory(
    exit_chain,
    get_session_history=get_history,
    input_messages_key="input",       # Required dummy input
    history_messages_key="chat_history",
    configurable={"session_id": True}
)
