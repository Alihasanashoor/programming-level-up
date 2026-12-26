"""POST /api/chat/{bot_id}: send the conversation to a tutor and get its reply."""
from fastapi import APIRouter, HTTPException
from app.services.groq import TutorUnavailable, ask_tutor

from app.core.config import get_settings
from app.schemas.chat import ChatRequest, ChatResponse


router = APIRouter(prefix="/api/chat", tags=["chat"])

# Only the last N messages go to Chatbase, so a very long chat can't blow up the request.
MAX_HISTORY = 6

@router.post("/{bot_id}", response_model=ChatResponse)
def chat(bot_id: str, request: ChatRequest):
    bot = get_settings().bots.get(bot_id)
    if not bot:
        raise HTTPException(404, "Unknown bot")

    last = request.messages[-1]
    if last.role !="user" or not last.content.strip():
        raise HTTPException(422, "The last message must be a non-empty user message.")

    history = [message.model_dump() for message in request.messages[-MAX_HISTORY:]]
    try:
        reply = ask_tutor(bot.instructions, history)
    except TutorUnavailable:
        raise HTTPException(502, "The tutor is unavailable right now. Try again.")
    return ChatResponse(reply=reply)