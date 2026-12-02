from fastapi import APIRouter, Depends, status

from app.apps.submissions.dependencies import Submissions, limit_submissions
from app.apps.submissions.schemas import SubmissionInput, SubmissionReceipt
from app.core.schemas import ErrorResponse

router = APIRouter(tags=["submissions"])


@router.post(
    "/submissions",
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(limit_submissions)],
    responses={
        413: {"model": ErrorResponse, "description": "Request body too large"},
        422: {"model": ErrorResponse, "description": "Invalid submission"},
        429: {"model": ErrorResponse, "description": "Too many submissions from this client"},
    },
)
async def submit(data: SubmissionInput, service: Submissions) -> SubmissionReceipt:
    """Queue an account-free suggestion for private moderation. Nothing is published directly."""
    return await service.submit(data)
