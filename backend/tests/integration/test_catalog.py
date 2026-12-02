from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.apps.opportunities.cli import import_opportunities
from app.apps.opportunities.models import Opportunity


def test_migration_round_trip(database_settings, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", database_settings.database_url)
    config = Config("alembic.ini")
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    command.check(config)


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


def slugs(response):
    assert response.status_code == 200, response.text
    return [item["slug"] for item in response.json()["items"]]


async def test_public_visibility_and_metadata(client, records):
    result = await client.get("/health")
    assert result.json() == {"status": "ok", "database": "ok"}
    assert slugs(await client.get("/api/v1/opportunities")) == ["alpha", "beta", "delta", "epsilon"]
    stats = (await client.get("/api/v1/stats")).json()
    assert stats == {"published": 5, "available": 4, "verified": 0, "demo": 1, "countries": 2}
    filters = (await client.get("/api/v1/filters")).json()
    assert set(filters["countries"]) == {"Japan", "Kazakhstan"}
    assert len(filters["categories"]) == 6
    assert (await client.get("/api/v1/categories")).json() == filters["categories"]
    for slug in ["hidden-draft", "hidden-archived", "unknown"]:
        result = await client.get(f"/api/v1/opportunities/{slug}")
        assert result.status_code == 404
        assert result.json()["error"]["code"] == "opportunity_not_found"
    result = (await client.get("/api/v1/opportunities/gamma")).json()
    assert result["deadline_status"] == "expired"
    assert result["source_url"] == "https://example.org/source"
    assert "publication_status" not in result


async def test_filters_sorting_and_page_boundaries(client, records):
    path = "/api/v1/opportunities"
    assert slugs(await client.get(path, params={"q": "100% research"})) == ["alpha"]
    assert slugs(await client.get(path, params={"q": "_"})) == []
    assert slugs(
        await client.get(
            path,
            params={
                "q": "institute",
                "country": "japan",
                "category": "internship",
                "education_level": "graduate",
                "funding_type": "fully_funded",
            },
        )
    ) == ["beta"]
    assert slugs(
        await client.get(
            path,
            params={
                "deadline_from": records.isoformat(),
                "deadline_to": (records + timedelta(days=3)).isoformat(),
            },
        )
    ) == ["alpha"]
    assert slugs(await client.get(path, params={"sort": "deadline_desc"})) == [
        "epsilon",
        "alpha",
        "beta",
        "delta",
    ]
    assert slugs(
        await client.get(path, params={"sort": "deadline_asc", "include_expired": True})
    ) == [
        "gamma",
        "alpha",
        "epsilon",
        "beta",
        "delta",
    ]
    page = await client.get(path, params={"sort": "title_asc", "page": 2, "page_size": 2})
    assert slugs(page) == ["delta", "epsilon"]
    assert page.json()["total_pages"] == 2
    beyond = await client.get(path, params={"page": 9, "page_size": 1})
    assert slugs(beyond) == []
    assert beyond.json()["total"] == 4
    items = (await client.get(path)).json()["items"]
    assert {item["slug"]: item["deadline_status"] for item in items} == {
        "alpha": "upcoming",
        "beta": "rolling",
        "delta": "unknown",
        "epsilon": "upcoming",
    }
    response = await client.get(path, params={"page_size": 101})
    assert response.status_code == 422
    assert response.json()["error"]["fields"][0]["location"] == ["query", "page_size"]


async def test_database_constraints(database):
    sessions = async_sessionmaker(database)
    with pytest.raises(IntegrityError):
        async with sessions.begin() as session:
            session.add(
                make_record(1, "with-rolling-date", is_rolling=True, deadline=datetime.now(UTC))
            )
    with pytest.raises(IntegrityError):
        async with sessions.begin() as session:
            session.add_all([make_record(2, "duplicate"), make_record(3, "duplicate")])


async def test_seed_is_idempotent(database, database_settings):
    dataset = Path("../data/examples/opportunities.json")
    added, skipped = await import_opportunities(dataset, database_settings)
    assert added >= 20
    assert skipped == 0
    assert await import_opportunities(dataset, database_settings) == (0, added)
    async with database.connect() as connection:
        result = await connection.scalar(select(func.count()).select_from(Opportunity))
        assert result == added
