import re
import unicodedata
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.apps.opportunities.enums import PublicationStatus, VerificationStatus
from app.apps.opportunities.schemas import OpportunityInput
from app.apps.opportunities.service import OpportunityService
from app.apps.submissions.enums import SubmissionStatus
from app.apps.submissions.exceptions import (
    SlugUnavailable,
    SubmissionAlreadyReviewed,
    SubmissionNotFound,
)
from app.apps.submissions.models import Submission
from app.apps.submissions.repository import SubmissionRepository
from app.apps.submissions.schemas import SubmissionReview

# Letters that have no ASCII decomposition but appear in regional organization names.
TRANSLITERATION = str.maketrans(
    {"ı": "i", "ə": "a", "ø": "o", "æ": "ae", "ß": "ss", "ł": "l", "đ": "d"}
)


def slugify(text: str) -> str:
    text = text.lower().translate(TRANSLITERATION)
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    return slug[:160].rstrip("-") or "opportunity"


class ModerationService:
    """Private review use cases. The caller owns the single transaction and commits once."""

    def __init__(
        self, submissions: SubmissionRepository, opportunities: OpportunityService
    ) -> None:
        self.submissions = submissions
        self.opportunities = opportunities

    async def list(
        self, status: SubmissionStatus | None, limit: int = 50
    ) -> list[SubmissionReview]:
        rows = await self.submissions.list(status, limit)
        return [SubmissionReview.model_validate(row) for row in rows]

    async def show(self, submission_id: UUID) -> SubmissionReview:
        submission = await self.submissions.get(submission_id)
        if submission is None:
            raise SubmissionNotFound()
        return SubmissionReview.model_validate(submission)

    async def _pending(self, submission_id: UUID) -> Submission:
        submission = await self.submissions.lock(submission_id)
        if submission is None:
            raise SubmissionNotFound()
        if submission.status != SubmissionStatus.PENDING:
            raise SubmissionAlreadyReviewed(submission.status)
        return submission

    async def approve(
        self, submission_id: UUID, slug: str | None = None, note: str | None = None
    ) -> SubmissionReview:
        submission = await self._pending(submission_id)
        slug = slug or slugify(submission.title)
        if not await self.opportunities.slug_available(slug):
            raise SlugUnavailable(slug)
        # Reviewed metadata goes through the public Opportunities contract and its validation.
        # Approval publishes; it does not claim the source was verified.
        data = OpportunityInput(
            slug=slug,
            title=submission.title,
            organization=submission.organization,
            description=submission.description,
            category=submission.category,
            country=submission.country,
            education_level=submission.education_level,
            funding_type=submission.funding_type,
            funding_details=submission.funding_details,
            eligibility=submission.eligibility,
            application_url=submission.application_url,
            source_url=submission.source_url,
            deadline=submission.deadline,
            is_rolling=submission.is_rolling,
            publication_status=PublicationStatus.PUBLISHED,
            verification_status=VerificationStatus.UNVERIFIED,
        )
        opportunity = self.opportunities.add_published(data)
        try:
            await self.submissions.session.flush()
        except IntegrityError as exc:
            # A concurrent publication took the slug after the check above.
            raise SlugUnavailable(slug) from exc
        self._close(submission, SubmissionStatus.APPROVED, note)
        submission.opportunity_id = opportunity.id
        await self.submissions.session.flush()
        return SubmissionReview.model_validate(submission)

    async def reject(self, submission_id: UUID, note: str | None = None) -> SubmissionReview:
        submission = await self._pending(submission_id)
        self._close(submission, SubmissionStatus.REJECTED, note)
        await self.submissions.session.flush()
        return SubmissionReview.model_validate(submission)

    @staticmethod
    def _close(submission: Submission, status: SubmissionStatus, note: str | None) -> None:
        submission.status = status
        submission.reviewed_at = datetime.now(UTC)
        if note:
            submission.moderation_note = note.strip()[:4_000]
