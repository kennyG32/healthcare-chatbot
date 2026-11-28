"""Healthcare chat box backend (the "API").

Run:  uvicorn app:app --reload
Then open http://localhost:8000 in your browser.
"""
import os

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Instructions sent to the AI with every conversation. This is what makes it a
# *healthcare* assistant instead of a general chatbot.
SYSTEM_PROMPT = """You are a friendly healthcare information assistant.
- Give general, easy-to-understand health information.
- Never diagnose a condition or prescribe medication or doses.
- Encourage users to see a doctor or pharmacist for personal medical advice.
- If symptoms sound serious, tell the user to contact emergency services immediately.
- Keep answers short and clear."""

EMERGENCY_WORDS = [
    "chest pain", "can't breathe", "cannot breathe", "difficulty breathing",
    "unconscious", "suicide", "kill myself", "overdose", "severe bleeding",
    "stroke", "heart attack", "seizure",
]

EMERGENCY_REPLY = (
    "This sounds like it could be a medical emergency. Please call your local "
    "emergency number now (for example 999 in the UK, 911 in the US, 112 in the EU "
    "and Nigeria). If you are having thoughts of harming yourself, please contact "
    "a crisis line or someone you trust right away."
)

app = FastAPI(title="Healthcare Chat Box API")


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]  # the whole conversation so far


class ChatReply(BaseModel):
    reply: str
    emergency: bool = False
    demo_mode: bool = False


def is_emergency(text: str) -> bool:
    text = text.lower()
    return any(word in text for word in EMERGENCY_WORDS)


def ask_ai(messages: list[ChatMessage]) -> str:
    """Send the conversation to the AI model and return its answer."""
    from openai import OpenAI

    client = OpenAI()  # reads OPENAI_API_KEY from the environment
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "system", "content": SYSTEM_PROMPT}]
        + [m.model_dump() for m in messages],
    )
    return response.choices[0].message.content


def demo_answer(text: str) -> str:
    """Simple canned answers used when no API key is set, so the app still works."""
    text = text.lower()
    if "headache" in text:
        return ("Common causes of headaches include dehydration, stress, lack of sleep "
                "and eye strain. Drinking water and resting can help. See a doctor if "
                "it is sudden and severe, or keeps coming back.")
    if "fever" in text:
        return ("A fever is usually a sign your body is fighting an infection. Rest and "
                "drink fluids. Seek medical help if it is above 39.4°C (103°F), lasts "
                "more than 3 days, or comes with a stiff neck or rash.")
    if "sleep" in text:
        return ("Good sleep habits: keep a regular schedule, avoid screens and caffeine "
                "before bed, and keep your room dark and cool.")
    return ("I'm running in demo mode (no AI key set), so I only know a few topics: "
            "try asking about headaches, fever or sleep. Add an OPENAI_API_KEY to get "
            "full AI answers.")


@app.post("/api/chat", response_model=ChatReply)
def chat(request: ChatRequest) -> ChatReply:
    last_message = request.messages[-1].content if request.messages else ""

    if is_emergency(last_message):
        return ChatReply(reply=EMERGENCY_REPLY, emergency=True)

    if not os.getenv("OPENAI_API_KEY"):
        return ChatReply(reply=demo_answer(last_message), demo_mode=True)

    return ChatReply(reply=ask_ai(request.messages))


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "demo_mode": not os.getenv("OPENAI_API_KEY")}


@app.get("/")
def home() -> FileResponse:
    return FileResponse("static/index.html")


app.mount("/static", StaticFiles(directory="static"), name="static")
