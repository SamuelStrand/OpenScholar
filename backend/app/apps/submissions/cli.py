from collections.abc import Awaitable, Callable
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.apps.opportunities.repository import OpportunityRepository
from app.apps.opportunities.service import OpportunityService
from app.apps.submissions.enums import SubmissionStatus
from app.apps.submissions.moderation import ModerationService
from app.apps.submissions.repository import SubmissionRepository
from app.apps.submissions.schemas import SubmissionReview
from app.core.config import Settings
from app.db.session import create_engine


async def in_transaction[T](
    settings: Settings, use_case: Callable[[ModerationService], Awaitable[T]]
) -> T:
    """Run one moderation use case in one session and one transaction.

    Every write commits together at the end, or rolls back together on any error.
    """
    engine = create_engine(settings.database_url)
    try:
        async with async_sessionmaker(engine, expire_on_commit=False).begin() as session:
            return await use_case(moderation(session))
    finally:
        await engine.dispose()


def moderation(session: AsyncSession) -> ModerationService:
    return ModerationService(
        SubmissionRepository(session), OpportunityService(OpportunityRepository(session))
    )


def summary_line(item: SubmissionReview) -> str:
    deadline = (
        "rolling"
        if item.is_rolling
        else (item.deadline.date().isoformat() if item.deadline else "no deadline")
    )
    return (
        f"{item.id}  {item.status:<8}  {item.created_at:%Y-%m-%d}  "
        f"{item.title} — {item.organization} ({item.country}, {deadline})"
    )


def details(item: SubmissionReview) -> str:
    rows = [
        ("ID", item.id),
        ("Status", item.status),
        ("Received", f"{item.created_at:%Y-%m-%d %H:%M} UTC"),
        ("Title", item.title),
        ("Organization", item.organization),
        ("Category", item.category),
        ("Country", item.country),
        ("Education", item.education_level),
        ("Funding", f"{item.funding_type}: {item.funding_details}"),
        ("Eligibility", item.eligibility),
        ("Deadline", "rolling" if item.is_rolling else (item.deadline or "not listed")),
        ("Application", item.application_url),
        ("Source", item.source_url),
        ("Contact (private)", item.submitter_email or "none"),
        ("Note (private)", item.moderation_note or "none"),
        ("Opportunity", item.opportunity_id or "not published"),
        ("Description", item.description),
    ]
    return "\n".join(f"{label:>18}: {value}" for label, value in rows)


def parse_status(value: str) -> SubmissionStatus | None:
    return None if value == "all" else SubmissionStatus(value)


def parse_id(value: str) -> UUID:
    return UUID(value)
