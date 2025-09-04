import streamlit as st
import sys
import os

# === Add 'app' folder to sys.path ===
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app')))

from modules.main import orchestrate_conversation_with_memory, generate_session_id
from modules.exit_agent import store

# === Session State Init ===
if "session_id" not in st.session_state:
    st.session_state.session_id = generate_session_id()
    st.session_state.history = []
    st.session_state.started = False
    st.session_state.terminated = False

st.set_page_config(page_title="Python Developer Assistant", page_icon="🤖")
st.title("🤖 Python Developer Assistant")

# === Start with phone ===
if not st.session_state.started:
    phone = st.text_input("📱 Enter your phone number to begin:", key="phone_input")
    if phone:
        st.session_state.history.append(("user", phone))
        st.session_state.history.append(
            ("assistant", "Thanks for applying for the Python Dev position. "
                          "I'll be happy to answer your questions about this job or schedule an interview.")
        )
        st.session_state.started = True
        st.rerun()
    st.stop()

# === Show chat history ===
for role, msg in st.session_state.history:
    st.chat_message(role).write(msg)

# === Input ===
if not st.session_state.terminated:
    user_input = st.chat_input("Ask or schedule...")
    if user_input:
        st.session_state.history.append(("user", user_input))

        with st.spinner("🤖 Thinking..."):
            try:
                should_continue = orchestrate_conversation_with_memory(
                    user_input, session_id=st.session_state.session_id
                )

                # Fetch last assistant message
                assistant_messages = [
                    m.content for m in store[st.session_state.session_id].messages if m.type == "ai"
                ]
                if assistant_messages:
                    last_msg = assistant_messages[-1]
                    st.session_state.history.append(("assistant", last_msg))

                if not should_continue:
                    st.session_state.terminated = True
                    st.session_state.history.append(("assistant", "👋 The assistant has ended the conversation."))

                st.rerun()
            except Exception as e:
                st.error(f"❌ Error: {e}")
