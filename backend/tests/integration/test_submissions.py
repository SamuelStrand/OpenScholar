from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.apps.submissions.models import Submission


def proposal(**fields):
    values = {
        "title": "Steppe Data Science Summer School",
        "organization": "Almaty Open Data Lab",
        "description": "Two-week summer school on open data methods for students.",
        "category": "summer_school",
        "country": "Kazakhstan",
        "education_level": "undergraduate",
        "funding_type": "partially_funded",
        "funding_details": "Tuition waiver and shared housing",
        "eligibility": "Second-year students and above",
        "application_url": "https://example.org/apply",
        "source_url": "https://example.org/program",
        "deadline": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "submitter_email": "student@example.org",
    }
    return values | fields


async def stored(database) -> list[Submission]:
    async with async_sessionmaker(database)() as session:
        return list(await session.scalars(select(Submission)))


async def test_submission_is_pending_private_and_unpublished(client, database):
    response = await client.post("/api/v1/submissions", json=proposal())
    assert response.status_code == 202, response.text
    body = response.json()
    assert body["status"] == "pending"
    assert "student@example.org" not in response.text

    [submission] = await stored(database)
    assert str(submission.id) == body["id"]
    assert submission.status == "pending"
    assert submission.submitter_email == "student@example.org"
    assert submission.reviewed_at is None and submission.opportunity_id is None

    catalog = (await client.get("/api/v1/opportunities")).json()
    assert catalog["total"] == 0
    assert (await client.get("/api/v1/submissions")).status_code == 405


async def test_submission_validation_rejects_unsafe_input(client, database):
    past = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    cases = [
        proposal(application_url="javascript:alert(1)"),
        proposal(source_url="ftp://example.org/file"),
        proposal(source_url="https://user:secret@example.org"),
        proposal(deadline=past),
        proposal(is_rolling=True),
        proposal(submitter_email="not-an-email"),
        proposal(category="lottery"),
        proposal(title="x" * 201),
        proposal(publication_status="published"),
    ]
    for payload in cases:
        response = await client.post("/api/v1/submissions", json=payload)
        assert response.status_code == 422, payload
        assert "secret" not in response.text
    assert await stored(database) == []


async def test_blank_email_is_optional_and_honeypot_is_discarded(client, database):
    response = await client.post(
        "/api/v1/submissions", json=proposal(submitter_email="", deadline=None, is_rolling=True)
    )
    assert response.status_code == 202
    bot = await client.post("/api/v1/submissions", json=proposal(website="https://spam.example"))
    assert bot.status_code == 202 and bot.json()["status"] == "pending"

    [submission] = await stored(database)
    assert submission.submitter_email is None and submission.is_rolling


async def test_submissions_are_rate_limited_per_client(client, database):
    client._transport.app.state.submission_limiter.limit = 2
    statuses = [
        (await client.post("/api/v1/submissions", json=proposal())).status_code for _ in range(3)
    ]
    assert statuses == [202, 202, 429]
    async with async_sessionmaker(database)() as session:
        assert await session.scalar(select(func.count()).select_from(Submission)) == 2
