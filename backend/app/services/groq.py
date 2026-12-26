"""Talks to the Groq API. The API key stays here on the backend, never in the browser."""
import logging

import httpx

from app.core.config import get_settings

log = logging.getLogger(__name__)

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

class TutorUnavailable(Exception):
    """Groq failed or timed out. The router turns this into a friendly 'try again' message."""

def ask_tutor(instructions: str, messages: list[dict]) -> str:
    """Send the tutor's instructions plus the conversation to Groq and return the reply text."""

    settings = get_settings()

    try:
        response = httpx.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {settings.groq_api_key}"},
            json={
                "model": settings.groq_model,
                # Groq has no saved bots, so the instructions go first in every request.
                "messages": [{"role": "system", "content": instructions}, *messages],
                "reasoning_effort": "low", # simple questions, so don't spend tokens on long thinking
                "max_completion_tokens": 900, # keeps replies short and inside the per-minute token limit
            },
            timeout=30,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"] or "No response from the tutor."
    except (httpx.HTTPError, ValueError, LookupError) as error: # ValueError: the reply wasn't valid JSON
        log.error("Groq request failed: %r", error) # 401 = wrong key, 429 = free limit reached
        raise TutorUnavailable from error