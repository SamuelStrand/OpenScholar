import csv
from datetime import UTC, datetime
from io import StringIO

from app.apps.exports.schemas import (
    ATTRIBUTION,
    CODE_REPOSITORY,
    LICENSE_NAME,
    LICENSE_URL,
    NOTICE,
    ExportLicense,
    ExportMetadata,
    OpportunityExport,
)
from app.apps.opportunities.schemas import OpportunityDetails
from app.apps.opportunities.service import OpportunityService

EXPORT_LIMIT = 10_000
CSV_COLUMNS = list(OpportunityDetails.model_fields)
# Spreadsheet applications evaluate cells that start with these characters as formulas.
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r", "\n")


def neutralize(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    text = str(value)
    return "'" + text if text.startswith(FORMULA_PREFIXES) else text


class ExportService:
    """Public downloads built only from the Opportunities public projection."""

    def __init__(self, opportunities: OpportunityService) -> None:
        self.opportunities = opportunities

    async def snapshot(self) -> OpportunityExport:
        records, truncated = await self.opportunities.public_extract(EXPORT_LIMIT)
        return OpportunityExport(
            metadata=ExportMetadata(
                title="OpenScholar opportunity catalog",
                exported_at=datetime.now(UTC),
                record_count=len(records),
                truncated=truncated,
                license=ExportLicense(name=LICENSE_NAME, url=LICENSE_URL),
                attribution=ATTRIBUTION,
                notice=NOTICE,
                source=CODE_REPOSITORY,
                schema_url="/openapi.json#/components/schemas/OpportunityDetails",
            ),
            records=records,
        )

    @staticmethod
    def to_csv(export: OpportunityExport) -> str:
        buffer = StringIO()
        writer = csv.writer(buffer, lineterminator="\r\n")
        writer.writerow(CSV_COLUMNS)
        for record in export.records:
            row = record.model_dump(mode="json")
            writer.writerow([neutralize(row[column]) for column in CSV_COLUMNS])
        return buffer.getvalue()
