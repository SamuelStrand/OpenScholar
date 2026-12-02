import asyncio
from uuid import UUID

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.apps.opportunities.cli import verify_opportunity
from app.apps.opportunities.exceptions import DemoCannotBeVerified
from app.apps.opportunities.models import Opportunity
from app.apps.submissions.cli import in_transaction
from app.apps.submissions.exceptions import (
    SlugUnavailable,
    SubmissionAlreadyReviewed,
    SubmissionNotFound,
)
from app.apps.submissions.models import Submission
from tests.integration.test_catalog import make_record
from tests.integration.test_submissions import proposal


async def submit(client, **fields) -> UUID:
    response = await client.post("/api/v1/submissions", json=proposal(**fields))
    assert response.status_code == 202, response.text
    return UUID(response.json()["id"])


async def counts(database) -> tuple[int, int]:
    async with async_sessionmaker(database)() as session:
        published = await session.scalar(select(func.count()).select_from(Opportunity))
        approved = await session.scalar(
            select(func.count()).select_from(Submission).where(Submission.status == "approved")
        )
        return published, approved


async def test_approval_publishes_once_and_links_the_submission(
    client, database, database_settings
):
    submission_id = await submit(client)
    review = await in_transaction(
        database_settings, lambda service: service.approve(submission_id, note="Checked source")
    )
    assert review.status == "approved" and review.opportunity_id is not None
    assert review.moderation_note == "Checked source"

    details = await client.get("/api/v1/opportunities/steppe-data-science-summer-school")
    assert details.status_code == 200
    public = details.json()
    assert public["verification_status"] == "unverified" and public["is_demo"] is False
    assert "student@example.org" not in details.text and "Checked source" not in details.text

    with pytest.raises(SubmissionAlreadyReviewed):
        await in_transaction(database_settings, lambda service: service.approve(submission_id))
    with pytest.raises(SubmissionAlreadyReviewed):
        await in_transaction(database_settings, lambda service: service.reject(submission_id))
    assert await counts(database) == (1, 1)


async def test_concurrent_approvals_publish_a_single_opportunity(
    client, database, database_settings
):
    submission_id = await submit(client)
    results = await asyncio.gather(
        *[
            in_transaction(database_settings, lambda service: service.approve(submission_id))
            for _ in range(3)
        ],
        return_exceptions=True,
    )
    assert sum(not isinstance(result, Exception) for result in results) == 1
    assert all(
        isinstance(result, SubmissionAlreadyReviewed)
        for result in results
        if isinstance(result, Exception)
    )
    assert await counts(database) == (1, 1)


async def test_duplicate_slug_rolls_back_every_write(client, database, database_settings):
    async with async_sessionmaker(database).begin() as session:
        session.add(make_record(1, "taken-slug"))
    submission_id = await submit(client)

    with pytest.raises(SlugUnavailable):
        await in_transaction(
            database_settings, lambda service: service.approve(submission_id, slug="taken-slug")
        )
    review = await in_transaction(database_settings, lambda service: service.show(submission_id))
    assert review.status == "pending" and review.reviewed_at is None
    assert await counts(database) == (1, 0)

    approved = await in_transaction(
        database_settings, lambda service: service.approve(submission_id, slug="fresh-slug")
    )
    assert approved.status == "approved"


async def test_rejection_and_listing(client, database, database_settings):
    first = await submit(client)
    second = await submit(client, title="Another Exchange Program")
    await in_transaction(database_settings, lambda service: service.reject(first, "Duplicate"))

    pending = await in_transaction(database_settings, lambda service: service.list("pending"))
    assert [item.id for item in pending] == [second]
    everything = await in_transaction(database_settings, lambda service: service.list(None))
    assert {item.status for item in everything} == {"pending", "rejected"}
    assert await counts(database) == (0, 0)
    with pytest.raises(SubmissionNotFound):
        await in_transaction(database_settings, lambda service: service.show(UUID(int=99)))


async def test_verification_is_a_separate_maintainer_action(client, database, database_settings):
    async with async_sessionmaker(database).begin() as session:
        session.add_all([make_record(1, "real-entry"), make_record(2, "demo-entry", is_demo=True)])

    when = await verify_opportunity("real-entry", database_settings)
    details = (await client.get("/api/v1/opportunities/real-entry")).json()
    assert details["verification_status"] == "verified"
    assert details["last_verified_at"].startswith(when.date().isoformat())

    with pytest.raises(DemoCannotBeVerified):
        await verify_opportunity("demo-entry", database_settings)
