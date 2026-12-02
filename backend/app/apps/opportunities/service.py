from datetime import UTC, datetime

from app.apps.opportunities.enums import (
    CATEGORY_LABELS,
    DeadlineStatus,
    EducationLevel,
    FundingType,
    PublicationStatus,
    VerificationStatus,
)
from app.apps.opportunities.exceptions import DemoCannotBeVerified, OpportunityNotFound
from app.apps.opportunities.models import Opportunity
from app.apps.opportunities.repository import OpportunityRepository
from app.apps.opportunities.schemas import (
    CALENDAR_LIMIT,
    CatalogQuery,
    CatalogStats,
    CategoryOption,
    DeadlineCalendar,
    DeadlineQuery,
    FilterOptions,
    OpportunityDetails,
    OpportunityInput,
    OpportunitySummary,
)
from app.shared.pagination import Page


def deadline_status(deadline: datetime | None, rolling: bool, now: datetime) -> DeadlineStatus:
    if rolling:
        return DeadlineStatus.ROLLING
    if deadline is None:
        return DeadlineStatus.UNKNOWN
    return DeadlineStatus.EXPIRED if deadline < now else DeadlineStatus.UPCOMING


def public_record[T: OpportunitySummary](
    model: type[T], opportunity: Opportunity, now: datetime
) -> T:
    # Read only attributes named by the public schema.
    fields = {
        name: getattr(opportunity, name) for name in model.model_fields if name != "deadline_status"
    }
    fields["deadline_status"] = deadline_status(opportunity.deadline, opportunity.is_rolling, now)
    return model.model_validate(fields)


class OpportunityService:
    def __init__(self, repository: OpportunityRepository) -> None:
        self.repository = repository

    async def catalog(self, query: CatalogQuery) -> Page[OpportunitySummary]:
        now = datetime.now(UTC)
        results, total = await self.repository.catalog(query, now)
        items = [public_record(OpportunitySummary, item, now) for item in results]
        return Page[OpportunitySummary].build(items, total, query.page, query.page_size)

    async def details(self, slug: str) -> OpportunityDetails:
        opportunity = await self.repository.find_public(slug)
        if opportunity is None:
            raise OpportunityNotFound()
        return public_record(OpportunityDetails, opportunity, datetime.now(UTC))

    async def deadlines(self, query: DeadlineQuery) -> DeadlineCalendar:
        now = datetime.now(UTC)
        fixed = await self.repository.deadlines(
            query.start, query.end, None if query.include_expired else now, CALENDAR_LIMIT + 1
        )
        rolling = await self.repository.rolling(CALENDAR_LIMIT + 1)
        return DeadlineCalendar(
            start=query.start.astimezone(UTC),
            end=query.end.astimezone(UTC),
            fixed=[public_record(OpportunitySummary, item, now) for item in fixed[:CALENDAR_LIMIT]],
            rolling=[
                public_record(OpportunitySummary, item, now) for item in rolling[:CALENDAR_LIMIT]
            ],
            truncated=len(fixed) > CALENDAR_LIMIT or len(rolling) > CALENDAR_LIMIT,
        )

    async def public_extract(self, limit: int) -> tuple[list[OpportunityDetails], bool]:
        """Every published record as its public detail projection, ordered by slug.

        Includes expired entries, marked by deadline_status, so reusers see the full history.
        Returns the records and whether the limit cut the extract short.
        """
        now = datetime.now(UTC)
        rows = await self.repository.public_extract(limit + 1)
        records = [public_record(OpportunityDetails, item, now) for item in rows[:limit]]
        return records, len(rows) > limit

    @staticmethod
    def categories() -> list[CategoryOption]:
        return [
            CategoryOption(value=value, label=label) for value, label in CATEGORY_LABELS.items()
        ]

    async def filters(self) -> FilterOptions:
        return FilterOptions(
            categories=self.categories(),
            countries=await self.repository.countries(),
            education_levels=list(EducationLevel),
            funding_types=list(FundingType),
        )

    async def stats(self) -> CatalogStats:
        return await self.repository.stats()

    async def slug_available(self, slug: str) -> bool:
        return not await self.repository.slug_exists(slug)

    async def mark_verified(self, slug: str, when: datetime) -> Opportunity:
        """Record a maintainer's source check. Publication is a separate decision."""
        opportunity = await self.repository.lock_by_slug(slug)
        if opportunity is None:
            raise OpportunityNotFound()
        if opportunity.is_demo:
            raise DemoCannotBeVerified()
        opportunity.verification_status = VerificationStatus.VERIFIED
        opportunity.last_verified_at = when
        return opportunity

    def add_published(self, data: OpportunityInput) -> Opportunity:
        """Stage publication in the caller's session. The outer use case flushes and commits."""
        fields = data.model_dump(exclude={"publication_status"})
        fields.update(application_url=str(data.application_url), source_url=str(data.source_url))
        opportunity = Opportunity(**fields, publication_status=PublicationStatus.PUBLISHED)
        self.repository.add(opportunity)
        return opportunity
