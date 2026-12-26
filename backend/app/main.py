"""Programming LevelUp API: creates the FastAPI app and plugs the pieces together.

Run (from the backend folder):  uvicorn app.main:app --reload --env-file .env
API docs while it runs:         http://localhost:8000/docs
"""
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.routers import bots, chat

# Show log lines (time, level, module, message) in the terminal and in `docker logs`.
# Without this, the errors logged in services/chatbase.py would have no timestamp or level.
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Code before `yield` runs once at startup, code after it would run at shutdown."""
    get_settings()  # check the config now, so a missing key stops the app here, not mid-chat
    yield


# The app object uvicorn looks for: "app.main:app" means the variable `app` in app/main.py.
app = FastAPI(title="Programming LevelUp", lifespan=lifespan)

# Plug in the routes. Each router already carries its own prefix (/api/bots and /api/chat).
app.include_router(bots.router)
app.include_router(chat.router)


@app.get("/api/health", tags=["health"])
def health():
    """Returns ok while the server is up. The Dockerfile's HEALTHCHECK calls this."""
    return {"status": "ok"}


# If the React app has been built (frontend/dist exists), serve it from this server too,
# so the finished site runs on one port. If the folder isn't there, this is skipped.
# Keep it last: "/" matches every URL, so the /api routes must be registered before it.
FRONTEND_DIST = Path(os.environ.get("FRONTEND_DIST", Path(__file__).parents[2] / "frontend" / "dist"))
if FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
