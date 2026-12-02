from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.exception_handlers import error_response
from app.db.session import DatabaseSession

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: str
    database: str


@router.get(
    "/health", response_model=Health, responses={503: {"description": "Database unavailable"}}
)
async def health(session: DatabaseSession):
    try:
        await session.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError, TimeoutError):
        return error_response(503, "database_unavailable", "The database is unavailable.")
    return Health(status="ok", database="ok")
