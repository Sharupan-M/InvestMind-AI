"""
Turn the app's own exceptions into clear HTTP error responses.

Every error response has the same shape, so the frontend can always show
`detail` to the user:
    {"detail": "No data for ticker 'XYZ'"}
"""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.agents.llm_client import (
    LLMNotConfiguredError,
    LLMRequestError,
    LLMResponseError,
)
from app.services.company_service import CompanyDataError, CompanyNotFoundError
from app.services.research_store import ResearchRunNotFoundError

logger = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(CompanyNotFoundError)
    def company_not_found(request: Request, error: CompanyNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(error)})

    @app.exception_handler(ResearchRunNotFoundError)
    def research_run_not_found(request: Request, error: ResearchRunNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(error)})

    @app.exception_handler(CompanyDataError)
    def company_data_error(request: Request, error: CompanyDataError):
        # A broken data file is our problem, not the user's: log the details
        # for the developer and return a general message.
        logger.error("Company data error: %s", error)
        return JSONResponse(
            status_code=500,
            content={"detail": "The company's data file is invalid. "
                     "Check the server log for details."},
        )

    # Gemini problems. The full error goes to the server log; the user gets
    # a short message saying what to do.
    @app.exception_handler(LLMNotConfiguredError)
    def llm_not_configured(request: Request, error: LLMNotConfiguredError):
        logger.error("Gemini not configured: %s", error)
        return JSONResponse(
            status_code=503,
            content={"detail": "AI analysis is not configured on the server. "
                     "Set GEMINI_API_KEY and GEMINI_MODEL in backend/.env."},
        )

    @app.exception_handler(LLMRequestError)
    def llm_request_failed(request: Request, error: LLMRequestError):
        logger.error("Gemini request failed: %s", error)
        return JSONResponse(
            status_code=502,
            content={"detail": "The AI service could not be reached or is "
                     "overloaded. Please try again in a minute."},
        )

    @app.exception_handler(LLMResponseError)
    def llm_bad_response(request: Request, error: LLMResponseError):
        logger.error("Gemini returned an unusable answer: %s", error)
        return JSONResponse(
            status_code=502,
            content={"detail": "The AI service returned an unusable answer. "
                     "Please try again."},
        )
