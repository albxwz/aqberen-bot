import os
import google.generativeai as genai
from faq_data import FAQ_TEXT

genai.configure(api_key=os.environ["GEMINI_API_KEY"])

_model = genai.GenerativeModel(
    model_name="gemini-2.0-flash",
    system_instruction=FAQ_TEXT,
)

# Per-user chat sessions: {user_id: ChatSession}
_sessions: dict[int, genai.ChatSession] = {}


def get_response(user_id: int, user_message: str) -> str:
    if user_id not in _sessions:
        _sessions[user_id] = _model.start_chat(history=[])

    chat = _sessions[user_id]
    response = chat.send_message(user_message)
    return response.text


def reset_session(user_id: int) -> None:
    _sessions.pop(user_id, None)
