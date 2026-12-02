from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.apps.submissions.enums import SubmissionStatus
from app.apps.submissions.models import Submission


class SubmissionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, submission: Submission) -> None:
        self.session.add(submission)
        await self.session.flush()

    async def get(self, submission_id: UUID) -> Submission | None:
        return await self.session.get(Submission, submission_id)

    async def lock(self, submission_id: UUID) -> Submission | None:
        """Lock the row until the surrounding transaction ends, serializing reviews."""
        return await self.session.scalar(
            select(Submission)
            .where(Submission.id == submission_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

    async def list(self, status: SubmissionStatus | None, limit: int) -> list[Submission]:
        statement = select(Submission).order_by(Submission.created_at, Submission.id).limit(limit)
        if status is not None:
            statement = statement.where(Submission.status == status)
        return list(await self.session.scalars(statement))
