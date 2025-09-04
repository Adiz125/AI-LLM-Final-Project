# streamlit_app/utils.py

def save_chat_as_text(chat_history):
    """
    מקבל רשימה של הודעות ומחזיר טקסט פורמטי להורדה.
    """
    return "\n".join(f"{speaker}: {msg}" for speaker, msg in chat_history)
