"""
Entry point of the backend.

Start the server from the backend/ folder:
    uvicorn app.main:app --reload

Then open http://localhost:8000/docs for the interactive Swagger UI.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.errors import register_error_handlers
from app.routes import companies, market, news, research

# Show the app's own log lines (e.g. "Gemini ... answered in 12.3s") in the
# terminal next to uvicorn's request lines.
logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(name)s: %(message)s")
# ...but not the libraries' own request-by-request chatter.
for noisy in ("httpx", "google_genai"):
    logging.getLogger(noisy).setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs once when the server starts: create any missing tables."""
    init_db()
    yield


app = FastAPI(
    lifespan=lifespan,
    title=settings.app_name,
    description="AI-powered research for Colombo Stock Exchange companies. "
    "Educational use only, not investment advice.",
    version="1.1.0",
)

# CORS: browsers block a page on one address (React, port 5173) from calling
# an API on another (FastAPI, port 8000) unless the API explicitly allows it.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)
app.include_router(companies.router)
app.include_router(research.router)
app.include_router(news.router)
app.include_router(market.router)


@app.get("/health", tags=["system"])
def health_check() -> dict:
    """Simple check that the server is running."""
    return {"status": "ok", "app": settings.app_name}
