import asyncio
from datetime import UTC, datetime
from pathlib import Path

from pydantic import TypeAdapter
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.apps.opportunities.models import Opportunity
from app.apps.opportunities.repository import OpportunityRepository
from app.apps.opportunities.schemas import OpportunityInput
from app.apps.opportunities.service import OpportunityService
from app.core.config import Settings
from app.db.session import create_engine


async def import_opportunities(path: Path, settings: Settings) -> tuple[int, int]:
    records = TypeAdapter(list[OpportunityInput]).validate_json(
        await asyncio.to_thread(path.read_bytes)
    )
    engine = create_engine(settings.database_url)
    sessions = async_sessionmaker(engine)
    added = 0
    try:
        async with sessions.begin() as session:
            for record in records:
                fields = record.model_dump()
                fields.update(
                    application_url=str(record.application_url), source_url=str(record.source_url)
                )
                statement = (
                    insert(Opportunity)
                    .values(**fields)
                    .on_conflict_do_nothing(index_elements=[Opportunity.slug])
                    .returning(Opportunity.id)
                )
                if await session.scalar(statement) is not None:
                    added += 1
    finally:
        await engine.dispose()
    return added, len(records) - added


async def verify_opportunity(slug: str, settings: Settings) -> datetime:
    """Record that a maintainer compared the entry with its official source just now."""
    engine = create_engine(settings.database_url)
    try:
        async with async_sessionmaker(engine).begin() as session:
            service = OpportunityService(OpportunityRepository(session))
            opportunity = await service.mark_verified(slug, datetime.now(UTC))
            return opportunity.last_verified_at
    finally:
        await engine.dispose()
