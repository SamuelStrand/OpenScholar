import csv
import json
from io import StringIO

from sqlalchemy.ext.asyncio import async_sessionmaker

from app.apps.exports.service import neutralize
from tests.integration.conftest import make_record


async def test_json_export_has_metadata_and_only_public_fields(client, records):
    response = await client.get("/api/v1/export/json")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    assert 'filename="openscholar-opportunities-' in response.headers["content-disposition"]
    assert 'rel="license"' in response.headers["link"]

    body = json.loads(response.text)
    metadata = body["metadata"]
    assert metadata["license"]["name"] == "CC0-1.0"
    assert metadata["record_count"] == 5 and metadata["truncated"] is False
    assert "official source" in metadata["attribution"]
    # Published records only, including expired ones, ordered by slug.
    assert [item["slug"] for item in body["records"]] == [
        "alpha",
        "beta",
        "delta",
        "epsilon",
        "gamma",
    ]
    gamma = body["records"][-1]
    assert gamma["deadline_status"] == "expired" and gamma["is_demo"] is True
    assert {"verification_status", "source_url", "last_verified_at"} <= gamma.keys()
    assert "publication_status" not in gamma and "created_at" not in gamma


async def test_csv_export_neutralizes_formulas_and_excludes_private_data(client, database, records):
    async with async_sessionmaker(database).begin() as session:
        session.add(
            make_record(
                20,
                "formula-entry",
                title='=HYPERLINK("https://evil.example")',
                organization="+Cmd",
                eligibility="@SUM(1,1)",
            )
        )
    await client.post(
        "/api/v1/submissions",
        json={
            "title": "Private Pending Proposal",
            "organization": "Somebody",
            "description": "A pending proposal that must stay out of exports.",
            "category": "grant",
            "country": "Kazakhstan",
            "education_level": "any",
            "funding_type": "unspecified",
            "funding_details": "Unknown",
            "eligibility": "Anyone",
            "application_url": "https://example.org/a",
            "source_url": "https://example.org/s",
            "submitter_email": "secret@example.org",
        },
    )

    response = await client.get("/api/v1/export/csv")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8"
    assert response.headers["x-record-count"] == "6"
    text = response.content.decode("utf-8-sig")
    assert "secret@example.org" not in text and "Private Pending Proposal" not in text
    assert "hidden-draft" not in text and "hidden-archived" not in text

    rows = list(csv.DictReader(StringIO(text)))
    assert len(rows) == 6
    entry = next(row for row in rows if row["slug"] == "formula-entry")
    assert entry["title"].startswith("'=") and entry["organization"] == "'+Cmd"
    assert entry["eligibility"] == "'@SUM(1,1)"
    assert {row["is_demo"] for row in rows} == {"true", "false"}


def test_neutralize_cells() -> None:
    assert neutralize("=1+1") == "'=1+1"
    assert neutralize("-2") == "'-2"
    assert neutralize("\tcmd") == "'\tcmd"
    assert neutralize("Plain text") == "Plain text"
    assert neutralize(None) == "" and neutralize(True) == "true"
