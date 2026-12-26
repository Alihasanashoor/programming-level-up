"""App settings, read once from environment variables when the app starts.

If a required variable is missing the app refuses to start with a clear
message, instead of failing later with a vague error in the middle of a chat.
"""

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


REQUIRED_VARS = ("GROQ_API_KEY",)

# One text file per tutor: its instructions and example answers. Edit a file to "retrain" that tutor.
PROMPTS = Path(__file__).parents[1] / "prompts"

@dataclass(frozen=True)
class Bot:
    """One tutor. Adding a tutor means adding one Bot(...) below"""
    id: str
    name: str               # shown on the home screen 
    instructions: str       # sent to Groq before every conversation
    greeting: str

@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    groq_model: str
    bots: dict[str, Bot]

@lru_cache  # read the environment once, then reuse the same Settings everywhere
def get_settings() -> Settings:
    env = os.environ
    missing = [name for name in REQUIRED_VARS if not env.get(name)]
    if missing: 
        raise RuntimeError(
            f"Missing required environment variables: {', '.join(missing)}. "
        )

    bots = [
        Bot("basics", "Basics", (PROMPTS / "basics.md").read_text(encoding="utf-8"),
            "Hi! I'm Basics AI. Ask me about if statements, loops, switch, variables and data types."),

        Bot("intermediate", "Intermediate Concepts", (PROMPTS / "intermediate.md").read_text(encoding="utf-8"),
            "Hi! I'm Intermediate Concepts AI. Ask me about classes and objects, methods, inheritance, arrays and lists, and try/catch."),
    ]
    return Settings(
        groq_api_key=env["GROQ_API_KEY"],
        groq_model=env.get("GROQ_MODEL", "openai/gpt-oss-120b"),
        bots={bot.id: bot for bot in bots}
    )
