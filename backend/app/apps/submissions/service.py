from logging import getLogger
from uuid import uuid4

from app.apps.submissions.enums import SubmissionStatus
from app.apps.submissions.models import Submission
from app.apps.submissions.repository import SubmissionRepository
from app.apps.submissions.schemas import SubmissionInput, SubmissionReceipt

RECEIVED = "Thank you. A maintainer will review the suggestion before anything is published."


class SubmissionService:
    def __init__(self, repository: SubmissionRepository) -> None:
        self.repository = repository

    async def submit(self, data: SubmissionInput) -> SubmissionReceipt:
        if data.website:
            # Answer bots exactly like people, but keep their payload out of the queue.
            getLogger(__name__).info("Discarded a submission that filled the honeypot field")
            return SubmissionReceipt(id=uuid4(), status=SubmissionStatus.PENDING, message=RECEIVED)
        fields = data.model_dump(exclude={"website"})
        fields.update(application_url=str(data.application_url), source_url=str(data.source_url))
        submission = Submission(**fields, status=SubmissionStatus.PENDING)
        await self.repository.add(submission)
        await self.repository.session.commit()
        return SubmissionReceipt(
            id=submission.id, status=SubmissionStatus.PENDING, message=RECEIVED
        )
