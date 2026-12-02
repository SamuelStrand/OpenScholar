from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from app.apps.opportunities.enums import DeadlineStatus
from app.apps.opportunities.exceptions import OpportunityNotFound
from app.apps.opportunities.schemas import CatalogQuery, OpportunityInput
from app.apps.opportunities.service import OpportunityService, deadline_status
from app.shared.pagination import Page

NOW = datetime(2026, 12, 2, tzinfo=UTC)
DATA = {
    "slug": "sample-grant",
    "title": " Sample grant ",
    "organization": "Sample University",
    "description": "Research travel",
    "category": "grant",
    "country": "Kazakhstan",
    "education_level": "graduate",
    "funding_type": "partially_funded",
    "funding_details": "Travel expenses",
    "eligibility": "Graduate students",
    "application_url": "https://example.org/apply",
    "source_url": "https://example.org/",
}


@pytest.mark.parametrize(
    ("date", "rolling", "expected"),
    [
        (None, False, DeadlineStatus.UNKNOWN),
        (None, True, DeadlineStatus.ROLLING),
        (NOW, False, DeadlineStatus.UPCOMING),
        (NOW - timedelta(microseconds=1), False, DeadlineStatus.EXPIRED),
    ],
)
def test_deadline_rules(date, rolling, expected):
    assert deadline_status(date, rolling, NOW) == expected


@pytest.mark.parametrize(
    "values",
    [
        {"page": 0},
        {"page_size": 101},
        {"q": "a" * 201},
        {"sort": "anything"},
        {"deadline_from": "2027-01-01T12:00:00"},
        {"deadline_from": "2027-02-01T12:00:00Z", "deadline_to": "2027-01-01T12:00:00Z"},
    ],
)
def test_catalog_validation(values):
    with pytest.raises(ValidationError):
        CatalogQuery(**values)


@pytest.mark.parametrize(
    "fields",
    [
        {"application_url": "javascript:alert(1)"},
        {"source_url": "https://user:secret@example.org"},
        {"is_rolling": True, "deadline": NOW},
        {"verification_status": "verified"},
        {"is_demo": True, "verification_status": "verified", "last_verified_at": NOW},
    ],
)
def test_opportunity_validation(fields):
    with pytest.raises(ValidationError):
        OpportunityInput.model_validate(DATA | fields)


def test_opportunity_input_normalizes_text_and_time():
    record = OpportunityInput.model_validate(DATA | {"deadline": "2027-01-01T18:00:00+05:00"})
    assert record.title == "Sample grant"
    assert record.deadline.isoformat() == "2027-01-01T13:00:00+00:00"


async def test_service_pagination_and_missing_details():
    repo = AsyncMock()
    repo.catalog.return_value = ([], 21)
    repo.find_public.return_value = None
    service = OpportunityService(repo)
    page = await service.catalog(CatalogQuery(page=4, page_size=10))
    assert page.total == 21
    assert page.total_pages == 3
    assert page.items == []
    assert Page[int].build([], 0, 1, 20).total_pages == 0
    with pytest.raises(OpportunityNotFound):
        await service.details("missing")


def test_moderation_slugs_are_ascii_and_bounded() -> None:
    from app.apps.submissions.moderation import slugify

    assert slugify("Türkiye Bursları — 2027!") == "turkiye-burslari-2027"
    assert slugify("Ключ") == "opportunity"
    assert len(slugify("a " * 200)) <= 160


def test_official_dataset_is_valid_attributed_and_not_demo() -> None:
    import json
    from pathlib import Path

    from pydantic import TypeAdapter

    from app.apps.opportunities.schemas import OpportunityInput

    path = Path(__file__).parents[3] / "data/examples/official-opportunities.json"
    records = TypeAdapter(list[OpportunityInput]).validate_python(json.loads(path.read_text()))
    assert len({record.slug for record in records}) == len(records) >= 8
    for record in records:
        assert not record.is_demo
        assert record.source_url.scheme == "https" and record.application_url.scheme == "https"
        assert "example." not in str(record.source_url)
        # Verification is recorded only by a maintainer through the CLI, never in the fixture.
        assert record.verification_status == "unverified" and record.last_verified_at is None
