"""
Entry point of the backend.

Start the server from the backend/ folder:
    uvicorn app.main:app --reload

Then open http://localhost:8000/docs for the interactive Swagger UI.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.errors import register_error_handlers
from app.routes import companies

app = FastAPI(
    title=settings.app_name,
    description="AI-powered research for Colombo Stock Exchange companies. "
    "Educational use only, not investment advice.",
    version="0.1.0",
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


@app.get("/health", tags=["system"])
def health_check() -> dict:
    """Simple check that the server is running."""
    return {"status": "ok", "app": settings.app_name}
