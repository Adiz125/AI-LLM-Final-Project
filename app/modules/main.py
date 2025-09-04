from .main_agent import main_agent_with_memory
from .schedule_agent import schedule_executor
from .info_agent import info_executor
from .exit_agent import exit_chain_with_memory, get_history as get_exit_history, store

from langchain_community.chat_message_histories import ChatMessageHistory
import uuid

# === Utility ===
def extract_text(response):
    """Handles AIMessage, dict, or str outputs from any executor."""
    if hasattr(response, "content"):
        return response.content
    elif isinstance(response, dict) and "output" in response:
        return response["output"]
    else:
        return str(response)

def orchestrate_conversation_with_memory(user_input, session_id):
    from .main_agent import main_agent_with_memory
    from .schedule_agent import schedule_executor
    from .info_agent import info_executor
    from .exit_agent import exit_chain_with_memory, get_history as get_exit_history, store
    from langchain_community.chat_message_histories import ChatMessageHistory

    def extract_text(response):
        if hasattr(response, "content"):
            return response.content
        elif isinstance(response, dict) and "output" in response:
            return response["output"]
        else:
            return str(response)

    # === 1. Update chat history (user message) ===
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    store[session_id].add_user_message(user_input)

    # === 2. DEBUG print
    print("\n🐞 DEBUG: Chat history before invoking Main Agent")
    for i, msg in enumerate(store[session_id].messages):
        role = "🤓 USER" if msg.type == "human" else "🤖 ASSISTANT"
        print(f"{i+1:02d}. {role}: {msg.content}")

    # === 3. Run Main Agent
    print("\n🚀 Invoking Main Agent...")
    main_result = main_agent_with_memory.invoke(
        {"input": user_input},
        config={"configurable": {"session_id": session_id}}
    )
    intent_or_reply = main_result["output"]
    print("🔍 Main Agent returned:", repr(intent_or_reply))

    sub_response = None

    if "[EXIT_INTENT]" in intent_or_reply:
        print("🚪 Detected [EXIT_INTENT] from Main Agent. Skipping response.")
        return False

    elif "[SCHEDULE_INTENT]" in intent_or_reply:
        print("📥 Routing to Schedule Agent...")
        raw_response = schedule_executor.invoke({"input": user_input})
        sub_response = extract_text(raw_response)
        print("🗓️ Schedule Agent handled intent.")
        store[session_id].add_ai_message(sub_response)

        # ✅ Exit Agent check if scheduling is complete
        if "[SCHEDULING_COMPLETE]" in sub_response.upper():
            print("\n🕵️‍♀️ Detected [SCHEDULING_COMPLETE] — invoking Exit Agent immediately...")
            history = get_exit_history(session_id)
            for i, msg in enumerate(history.messages):
                role = "🤓 USER" if msg.type == "human" else "🤖 ASSISTANT"
                print(f"{i+1:02d}. {role}: {msg.content}")

            print("\n⏳ Invoking Exit Agent...")
            exit_raw = exit_chain_with_memory.invoke(
                {"input": "monitor"},
                config={"configurable": {"session_id": session_id}}
            )
            exit_response = extract_text(exit_raw)
            print("✅ Exit Agent returned:", repr(exit_response.strip()))

            if "[EXIT_INTENT]" in exit_response.upper():
                print("👋 Conversation ended by Exit Agent (after scheduling).")
                return False

    elif "[INFO_INTENT]" in intent_or_reply:
        print("📥 Routing to Info Agent...")
        raw_response = info_executor.invoke({"input": user_input})
        sub_response = extract_text(raw_response)
        print("📄 Info Agent handled intent.")
        store[session_id].add_ai_message(sub_response)

    else:
        print("💬 Interpreting as natural reply from Main Agent.")
        sub_response = intent_or_reply
        store[session_id].add_ai_message(sub_response)

    # === 4. Print assistant message
    print("🤖 ASSISTANT:", sub_response)

    # === 5. Run Exit Agent only after user response (if needed)
    last_msg = store[session_id].messages[-1]
    if last_msg.type == "human" or "[EXIT_INTENT]" in sub_response.upper():
        print("\n📤 DEBUG: Sending to Exit Agent")
        print("📄 Last assistant message:", sub_response)

        print("\n📝 Full chat history for session:", session_id)
        history = get_exit_history(session_id)
        for i, msg in enumerate(history.messages):
            role = "🤓 USER" if msg.type == "human" else "🤖 ASSISTANT"
            print(f"{i+1:02d}. {role}: {msg.content}")

        print("\n⏳ Invoking Exit Agent...")
        exit_raw = exit_chain_with_memory.invoke(
            {"input": "monitor"},
            config={"configurable": {"session_id": session_id}}
        )
        exit_response = extract_text(exit_raw)
        print("✅ Exit Agent returned:", repr(exit_response.strip()))

        if "[EXIT_INTENT]" in exit_response.upper():
            print("👋 Conversation ended by Exit Agent.")
            return False

    return True

# === Loop to run the assistant ===
def generate_session_id():
    return f"session_{uuid.uuid4().hex[:8]}"

if __name__ == "__main__":
    session_id = generate_session_id()
    print(f"👋 Welcome! New session started: {session_id}")
    print("Type your message. Type 'bye' or let the agent end the session.")

    new_chat_flag = 1

    while True:
        if new_chat_flag == 1:
            user_input = input("🤓 Enter your phone: ")
            print("Thanks for applying for Python Dev position. I'll be happy to answer your questions about this job or schedule an interview.")
            new_chat_flag = 0
            continue

        user_input = input("🤓 You: ").strip()

        if user_input.lower() in {"bye", "exit"}:
            print("👋 Exiting manually.")
            break

        try:
            should_continue = orchestrate_conversation_with_memory(user_input, session_id=session_id)
            if not should_continue:
                break
        except Exception as e:
            print(f"❌ Error: {e}")
            break
