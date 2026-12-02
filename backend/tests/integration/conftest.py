from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.apps.opportunities.models import Opportunity


def make_record(number, slug, **fields):
    values = {
        "id": UUID(int=number),
        "slug": slug,
        "title": slug.replace("-", " ").title(),
        "organization": "Sample Institute",
        "description": "Field research program",
        "category": "grant",
        "country": "Kazakhstan",
        "education_level": "graduate",
        "funding_type": "fully_funded",
        "funding_details": "Travel and study costs",
        "eligibility": "Graduate students",
        "application_url": "https://example.org/apply",
        "source_url": "https://example.org/source",
        "publication_status": "published",
    }
    return Opportunity(**(values | fields))


@pytest.fixture
async def records(database):
    now = datetime.now(UTC)
    sessions = async_sessionmaker(database)
    async with sessions.begin() as session:
        session.add_all(
            [
                make_record(1, "alpha", title="Alpha 100% Grant", deadline=now + timedelta(days=2)),
                make_record(2, "beta", is_rolling=True, country="Japan", category="internship"),
                make_record(3, "gamma", deadline=now - timedelta(days=1), is_demo=True),
                make_record(4, "delta", country="Japan", funding_type="self_funded"),
                make_record(
                    5, "hidden-draft", publication_status="draft", country="Private country"
                ),
                make_record(6, "hidden-archived", publication_status="archived"),
                make_record(
                    7, "epsilon", deadline=now + timedelta(days=7), education_level="doctoral"
                ),
            ]
        )
    return now
