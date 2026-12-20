"""
Turn the app's own exceptions into clear messages for the user.

Every error response has the same shape, so the frontend can always show
`detail` to the user:
    {"detail": "No data for ticker 'XYZ'"}

The same messages are used for analyses that run as background jobs
(app/services/research_jobs.py), where there is no HTTP response to fail.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.agents.llm_client import (
    LLMNotConfiguredError,
    LLMQuotaError,
    LLMRequestError,
    LLMResponseError,
)
from app.services.company_service import CompanyDataError, CompanyNotFoundError
from app.services.research_store import ResearchRunNotFoundError

logger = logging.getLogger(__name__)

# exception -> (HTTP status, message for the user, or None to show the
# exception's own text, and whether to log the full error for the developer)
KNOWN_ERRORS: dict[type[Exception], tuple[int, str | None, bool]] = {
    CompanyNotFoundError: (404, None, False),
    ResearchRunNotFoundError: (404, None, False),
    # A broken data file is our problem, not the user's.
    CompanyDataError: (500, "The company's data file is invalid. "
                            "Check the server log for details.", True),
    # Gemini problems: the user gets a short message saying what to do.
    LLMNotConfiguredError: (503, "AI analysis is not configured on the server. "
                                 "Set GEMINI_API_KEY and GEMINI_MODEL in backend/.env.", True),
    # Before LLMRequestError: a quota error is also a request error.
    LLMQuotaError: (429, "The Gemini API key has reached its usage limit. Free "
                         "limits reset over time (daily limits at midnight "
                         "Pacific time); try again later.", True),
    LLMRequestError: (502, "The AI service could not be reached or is "
                           "overloaded. Please try again in a minute.", True),
    LLMResponseError: (502, "The AI service returned an unusable answer. "
                            "Please try again.", True),
}

UNEXPECTED_ERROR = "Something went wrong during the analysis. Please try again."


def describe_error(error: Exception) -> tuple[int, str]:
    """(HTTP status, user-facing message) for any exception, logging the
    details where a developer needs them."""
    for error_type, (status, message, log) in KNOWN_ERRORS.items():
        if isinstance(error, error_type):
            if log:
                logger.error("%s: %s", error_type.__name__, error)
            return status, message or str(error)
    logger.exception("Unexpected error", exc_info=error)
    return 500, UNEXPECTED_ERROR


def register_error_handlers(app: FastAPI) -> None:
    def handle(request: Request, error: Exception) -> JSONResponse:
        status, message = describe_error(error)
        return JSONResponse(status_code=status, content={"detail": message})

    for error_type in KNOWN_ERRORS:
        app.add_exception_handler(error_type, handle)
