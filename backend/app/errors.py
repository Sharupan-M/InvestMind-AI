"""
Turn the app's own exceptions into clear HTTP error responses.

Every error response has the same shape, so the frontend can always show
`detail` to the user:
    {"detail": "No data for ticker 'XYZ'"}
"""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.services.company_service import CompanyDataError, CompanyNotFoundError

logger = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(CompanyNotFoundError)
    def company_not_found(request: Request, error: CompanyNotFoundError):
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
