"""GET /api/bots: the list of tutors the home screen shows."""
from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.chat import BotOut

router = APIRouter(prefix="/api/bots", tags=["bots"])

@router.get("", response_model=list[BotOut])
def list_bot():
    return [BotOut(id=bot.id, name=bot.name, greeting=bot.greeting) for bot in
            get_settings().bots.values()]