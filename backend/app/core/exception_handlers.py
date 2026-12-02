from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core.exceptions import (
    ApplicationError,
    BusinessValidationError,
    ConflictError,
    NotFoundError,
    RateLimitError,
)


def error_response(status: int, code: str, message: str, **details: object) -> JSONResponse:
    return JSONResponse(
        status_code=status, content={"error": {"code": code, "message": message, **details}}
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApplicationError)
    async def application_error(_request: Request, exc: ApplicationError) -> JSONResponse:
        statuses = {
            NotFoundError: 404,
            ConflictError: 409,
            BusinessValidationError: 422,
            RateLimitError: 429,
        }
        status = next((status for kind, status in statuses.items() if isinstance(exc, kind)), 400)
        response = error_response(status, exc.code, exc.message)
        if isinstance(exc, RateLimitError):
            response.headers["Retry-After"] = str(exc.retry_after)
        return response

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
