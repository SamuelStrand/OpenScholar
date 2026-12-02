from datetime import datetime

from sqlalchemy import Select, func, or_, select, true
from sqlalchemy.ext.asyncio import AsyncSession

from app.apps.opportunities.enums import CatalogSort, PublicationStatus, VerificationStatus
from app.apps.opportunities.models import Opportunity
from app.apps.opportunities.schemas import CatalogQuery, CatalogStats

AVAILABLE = or_(Opportunity.deadline.is_(None), Opportunity.deadline >= func.now())
PUBLIC = Opportunity.publication_status == PublicationStatus.PUBLISHED


class OpportunityRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def catalog(self, query: CatalogQuery, now: datetime) -> tuple[list[Opportunity], int]:
        statement = select(Opportunity.id).where(PUBLIC)
        if not query.include_expired:
            statement = statement.where(
                or_(Opportunity.deadline.is_(None), Opportunity.deadline >= now)
            )
        for column, value in (
            (Opportunity.category, query.category),
            (Opportunity.education_level, query.education_level),
            (Opportunity.funding_type, query.funding_type),
        ):
            if value is not None:
                statement = statement.where(column == value)
        if query.country:
            statement = statement.where(func.lower(Opportunity.country) == query.country.lower())
        if query.deadline_from is not None:
            statement = statement.where(Opportunity.deadline >= query.deadline_from)
        if query.deadline_to is not None:
            statement = statement.where(Opportunity.deadline <= query.deadline_to)

        # Treat wildcards as literal input and require every whitespace-separated term.
        for term in (query.q or "").split():
            statement = statement.where(
                or_(
                    Opportunity.title.icontains(term, autoescape=True),
                    Opportunity.organization.icontains(term, autoescape=True),
                    Opportunity.description.icontains(term, autoescape=True),
                )
            )

        ordering = {
            CatalogSort.NEWEST: Opportunity.created_at.desc(),
            CatalogSort.DEADLINE_ASC: Opportunity.deadline.asc().nulls_last(),
            CatalogSort.DEADLINE_DESC: Opportunity.deadline.desc().nulls_last(),
            CatalogSort.TITLE_ASC: func.lower(Opportunity.title).asc(),
        }
        return await self._page(statement, query, ordering[query.sort])

    async def _page(
        self, statement: Select, query: CatalogQuery, order
    ) -> tuple[list[Opportunity], int]:
        # One SQL statement yields matching counts and records from the same database snapshot,
        # including when the offset is beyond the last result.
        matches = statement.cte("matches")
        count = select(func.count()).select_from(matches).subquery()
        page = (
            select(Opportunity.id)
            .where(Opportunity.id.in_(select(matches.c.id)))
            .order_by(order, Opportunity.id)
            .offset((query.page - 1) * query.page_size)
            .limit(query.page_size)
            .subquery()
        )
        result = await self.session.execute(
            select(Opportunity, count.c[0])
            .select_from(count)
            .outerjoin(page, true())
            .outerjoin(Opportunity, Opportunity.id == page.c.id)
            .order_by(order, Opportunity.id)
        )
        rows = result.all()
        return [item for item, _ in rows if item is not None], rows[0][1]

    async def deadlines(
        self, start: datetime, end: datetime, not_before: datetime | None, limit: int
    ) -> list[Opportunity]:
        statement = select(Opportunity).where(
            PUBLIC, Opportunity.deadline >= start, Opportunity.deadline < end
        )
        if not_before is not None:
            statement = statement.where(Opportunity.deadline >= not_before)
        result = await self.session.scalars(
            statement.order_by(Opportunity.deadline, Opportunity.id).limit(limit)
        )
        return list(result)

    async def rolling(self, limit: int) -> list[Opportunity]:
        result = await self.session.scalars(
            select(Opportunity)
            .where(PUBLIC, Opportunity.is_rolling)
            .order_by(func.lower(Opportunity.title), Opportunity.id)
            .limit(limit)
        )
        return list(result)

    async def public_extract(self, limit: int) -> list[Opportunity]:
        result = await self.session.scalars(
            select(Opportunity).where(PUBLIC).order_by(Opportunity.slug).limit(limit)
        )
        return list(result)

    async def find_public(self, slug: str) -> Opportunity | None:
        return await self.session.scalar(
            select(Opportunity).where(PUBLIC, Opportunity.slug == slug)
        )

    async def countries(self) -> list[str]:
        column = func.min(Opportunity.country).label("country")
        result = await self.session.scalars(
            select(column).where(PUBLIC).group_by(func.lower(Opportunity.country)).order_by(column)
        )
        return list(result)

    async def stats(self) -> CatalogStats:
        counts = await self.session.execute(
            select(
                func.count().label("published"),
                func.count().filter(AVAILABLE).label("available"),
                func.count()
                .filter(Opportunity.verification_status == VerificationStatus.VERIFIED)
                .label("verified"),
                func.count().filter(Opportunity.is_demo).label("demo"),
                func.count(func.distinct(func.lower(Opportunity.country))).label("countries"),
            ).where(PUBLIC)
        )
        return CatalogStats.model_validate(counts.mappings().one())

    def add(self, opportunity: Opportunity) -> None:
        self.session.add(opportunity)

    async def slug_exists(self, slug: str) -> bool:
        return (
            await self.session.scalar(select(Opportunity.id).where(Opportunity.slug == slug))
            is not None
        )

    async def lock_by_slug(self, slug: str) -> Opportunity | None:
        return await self.session.scalar(
            select(Opportunity).where(Opportunity.slug == slug).with_for_update()
        )
