from logging import getLogger

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core.exceptions import (
    ApplicationError,
    BusinessValidationError,
    ConflictError,
    NotFoundError,
)

logger = getLogger(__name__)


def error_response(status: int, code: str, message: str, **details: object) -> JSONResponse:
    return JSONResponse(
        status_code=status, content={"error": {"code": code, "message": message, **details}}
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApplicationError)
    async def application_error(_request: Request, exc: ApplicationError) -> JSONResponse:
        statuses = {NotFoundError: 404, ConflictError: 409, BusinessValidationError: 422}
        status = next((status for kind, status in statuses.items() if isinstance(exc, kind)), 400)
        return error_response(status, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
        fields = [
            {"location": error["loc"], "message": error["msg"], "type": error["type"]}
            for error in exc.errors()
        ]
        return error_response(
            422, "validation_error", "Check the request parameters.", fields=fields
        )

    @app.exception_handler(HTTPException)
    async def http_error(_request: Request, exc: HTTPException) -> JSONResponse:
        messages = {404: "The requested endpoint does not exist.", 405: "Method not allowed."}
        response = error_response(
            exc.status_code,
            f"http_{exc.status_code}",
            messages.get(exc.status_code, "The request could not be completed."),
        )
        response.headers.update(exc.headers or {})
        return response

    @app.exception_handler(Exception)
    async def unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
        logger.error("Unhandled application error (%s)", type(exc).__name__)
        return error_response(500, "internal_error", "The request could not be completed.")
