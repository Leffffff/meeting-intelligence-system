"""Custom exception types and a single FastAPI exception handler.

What: Domain errors carrying an HTTP status + machine code, mapped to a JSON envelope.
Why: The spec mandates one exception handler translating custom errors to proper HTTP codes,
     so route handlers can raise meaningfully without repeating status/format logic.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.logging import get_logger

logger = get_logger(__name__)


class AppError(Exception):
    """Base class for expected application errors mapped to HTTP responses."""

    status_code: int = 500
    code: str = "internal_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ValidationError(AppError):
    """Input failed a domain validation rule (e.g. malformed transcript, oversized upload)."""

    status_code = 422
    code = "validation_error"


class NotFoundError(AppError):
    """A requested resource does not exist."""

    status_code = 404
    code = "not_found"


class GuardrailError(AppError):
    """A request violated a guardrail (size, length, unsafe content)."""

    status_code = 400
    code = "guardrail_violation"


class UpstreamError(AppError):
    """An upstream dependency (LLM / embedding / vector store) failed."""

    status_code = 502
    code = "upstream_error"


def _error_body(code: str, message: str) -> dict[str, object]:
    """Build the consistent error envelope returned to clients."""
    return {"success": False, "data": None, "error": {"code": code, "message": message}}


def register_exception_handlers(app: FastAPI) -> None:
    """Attach the app-wide handlers translating AppError and unexpected errors to JSON."""

    @app.exception_handler(AppError)
    async def _handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        logger.warning("app_error", code=exc.code, message=exc.message)
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.code, exc.message),
        )

    @app.exception_handler(Exception)
    async def _handle_unexpected(_: Request, exc: Exception) -> JSONResponse:
        logger.error("unhandled_error", error=str(exc), exc_info=exc)
        return JSONResponse(
            status_code=500,
            content=_error_body("internal_error", "An unexpected error occurred."),
        )
