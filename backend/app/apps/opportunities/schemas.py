from datetime import UTC, datetime
from typing import Annotated, Self
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.apps.opportunities.enums import (
    CatalogSort,
    Category,
    DeadlineStatus,
    EducationLevel,
    FundingType,
    PublicationStatus,
    VerificationStatus,
)

Slug = Annotated[
    str, StringConstraints(min_length=1, max_length=160, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
]


class OpportunityInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, hide_input_in_errors=True)

    slug: Slug
    title: str = Field(min_length=1, max_length=200)
    organization: str = Field(min_length=1, max_length=180)
    description: str = Field(min_length=1, max_length=12_000)
    category: Category
    country: str = Field(min_length=1, max_length=100)
    education_level: EducationLevel
    funding_type: FundingType
    funding_details: str = Field(min_length=1, max_length=4_000)
    eligibility: str = Field(min_length=1, max_length=4_000)
    application_url: HttpUrl
    source_url: HttpUrl
    deadline: AwareDatetime | None = None
    is_rolling: bool = False
    publication_status: PublicationStatus = PublicationStatus.DRAFT
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    is_demo: bool = False
    last_verified_at: AwareDatetime | None = None

    @field_validator("application_url", "source_url")
    @classmethod
    def forbid_url_credentials(cls, value: HttpUrl) -> HttpUrl:
        if value.username is not None or value.password is not None:
            raise ValueError("Links must not contain credentials")
        return value

    @field_validator("deadline", "last_verified_at")
    @classmethod
    def normalize_time(cls, value: datetime | None) -> datetime | None:
        return value.astimezone(UTC) if value is not None else None

    @model_validator(mode="after")
    def check_lifecycle(self) -> Self:
        if self.is_rolling and self.deadline is not None:
            raise ValueError("Rolling applications cannot have a fixed deadline")
        if (self.verification_status == VerificationStatus.VERIFIED) != (
            self.last_verified_at is not None
        ):
            raise ValueError("Verified opportunities require a verification timestamp")
        if self.is_demo and self.verification_status == VerificationStatus.VERIFIED:
            raise ValueError("Demo opportunities cannot be verified")
        return self


class CatalogQuery(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    q: str | None = Field(default=None, max_length=200)
    category: Category | None = None
    country: str | None = Field(default=None, min_length=1, max_length=100)
    education_level: EducationLevel | None = None
    funding_type: FundingType | None = None
    deadline_from: AwareDatetime | None = None
    deadline_to: AwareDatetime | None = None
    include_expired: bool = False
    sort: CatalogSort = CatalogSort.NEWEST
    page: int = Field(default=1, ge=1, le=1_000_000)
    page_size: int = Field(default=20, ge=1, le=100)

    @model_validator(mode="after")
    def validate_deadline_range(self) -> Self:
        if self.deadline_from and self.deadline_to and self.deadline_from > self.deadline_to:
            raise ValueError("The start of the deadline range must precede its end")
        return self


MAX_CALENDAR_DAYS = 400
CALENDAR_LIMIT = 500


class DeadlineQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start: AwareDatetime
    end: AwareDatetime
    include_expired: bool = False

    @model_validator(mode="after")
    def validate_window(self) -> Self:
        if self.start >= self.end:
            raise ValueError("The calendar window must end after it starts")
        if (self.end - self.start).days > MAX_CALENDAR_DAYS:
            raise ValueError(f"The calendar window can span at most {MAX_CALENDAR_DAYS} days")
        return self


class OpportunitySummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: Slug
    title: str
    organization: str
    category: Category
    country: str
    education_level: EducationLevel
    funding_type: FundingType
    deadline: AwareDatetime | None
    is_rolling: bool
    deadline_status: DeadlineStatus
    verification_status: VerificationStatus
    is_demo: bool


class OpportunityDetails(OpportunitySummary):
    description: str
    eligibility: str
    funding_details: str
    application_url: HttpUrl
    source_url: HttpUrl
    last_verified_at: AwareDatetime | None


class DeadlineCalendar(BaseModel):
    start: AwareDatetime
    end: AwareDatetime
    fixed: list[OpportunitySummary] = Field(
        description="Published fixed deadlines in the window [start, end), soonest first"
    )
    rolling: list[OpportunitySummary] = Field(
        description="Published entries that accept applications on a rolling basis"
    )
    truncated: bool = Field(description=f"True when more than {CALENDAR_LIMIT} entries matched")


class CategoryOption(BaseModel):
    value: Category
    label: str


class FilterOptions(BaseModel):
    categories: list[CategoryOption]
    countries: list[str]
    education_levels: list[EducationLevel]
    funding_types: list[FundingType]


class CatalogStats(BaseModel):
    published: int
    available: int
    verified: int
    demo: int
    countries: int
