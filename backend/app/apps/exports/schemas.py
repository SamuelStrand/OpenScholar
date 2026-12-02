from pydantic import AwareDatetime, BaseModel, HttpUrl

from app.apps.opportunities.schemas import OpportunityDetails

LICENSE_NAME = "CC0-1.0"
LICENSE_URL = "https://creativecommons.org/publicdomain/zero/1.0/"
CODE_REPOSITORY = "https://github.com/SamuelStrand/OpenScholar"
ATTRIBUTION = (
    "OpenScholar contributors. Original catalog metadata is dedicated under CC0 1.0. "
    "Each record links to its official source, and third-party pages keep their own terms."
)
NOTICE = (
    "Verify dates and eligibility on the official source before applying. Records with "
    "is_demo=true are synthetic examples. verification_status=verified means a maintainer "
    "compared the record with its official source at last_verified_at."
)


class ExportLicense(BaseModel):
    name: str
    url: HttpUrl


class ExportMetadata(BaseModel):
    title: str
    exported_at: AwareDatetime
    record_count: int
    truncated: bool
    license: ExportLicense
    attribution: str
    notice: str
    source: HttpUrl
    schema_url: str


class OpportunityExport(BaseModel):
    metadata: ExportMetadata
    records: list[OpportunityDetails]
