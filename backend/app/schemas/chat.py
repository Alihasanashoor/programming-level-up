"""The shapes of the JSON the API sends and receives. FastAPI validates them for us."""
from typing import Literal

from pydantic import BaseModel, Field

class BotOut(BaseModel):
    id: str
    name: str
    greeting: str

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)

class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1)

class ChatResponse(BaseModel):
    reply: str

