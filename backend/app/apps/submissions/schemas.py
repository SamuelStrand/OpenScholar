from datetime import UTC, datetime
from typing import Annotated, Literal, Self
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

from app.apps.opportunities.enums import Category, EducationLevel, FundingType
from app.apps.submissions.enums import SubmissionStatus

Email = Annotated[
    str, StringConstraints(max_length=254, pattern=r"^[^@\s]{1,64}@[^@\s]+\.[^@\s]+$")
]


class SubmissionInput(BaseModel):
    """Public proposal. Links are validated but never fetched by the server."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, hide_input_in_errors=True)

    title: str = Field(min_length=3, max_length=200)
    organization: str = Field(min_length=2, max_length=180)
    description: str = Field(min_length=20, max_length=4_000)
    category: Category
    country: str = Field(min_length=2, max_length=100)
    education_level: EducationLevel
    funding_type: FundingType
    funding_details: str = Field(min_length=3, max_length=2_000)
    eligibility: str = Field(min_length=3, max_length=2_000)
    application_url: HttpUrl
    source_url: HttpUrl
    deadline: AwareDatetime | None = None
    is_rolling: bool = False
    submitter_email: Email | None = None
    # Honeypot for simple bots. People never see this field.
    website: str = Field(default="", max_length=200)

    @field_validator("application_url", "source_url")
    @classmethod
    def forbid_url_credentials(cls, value: HttpUrl) -> HttpUrl:
        if value.username is not None or value.password is not None:
            raise ValueError("Links must not contain credentials")
        if len(str(value)) > 2083:
            raise ValueError("Links must be at most 2083 characters")
        return value

    @field_validator("submitter_email", mode="before")
    @classmethod
    def blank_email_is_absent(cls, value: object) -> object:
        return None if isinstance(value, str) and not value.strip() else value

    @field_validator("deadline")
    @classmethod
    def normalize_deadline(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        value = value.astimezone(UTC)
        if value < datetime.now(UTC):
            raise ValueError("The deadline has already passed")
        return value

    @model_validator(mode="after")
    def check_deadline_kind(self) -> Self:
        if self.is_rolling and self.deadline is not None:
            raise ValueError("Rolling applications cannot have a fixed deadline")
        return self


class SubmissionReceipt(BaseModel):
    id: UUID
    status: Literal[SubmissionStatus.PENDING]
    message: str


class SubmissionReview(BaseModel):
    """Private moderator view, used only by the CLI."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: SubmissionStatus
    created_at: AwareDatetime
    title: str
    organization: str
    description: str
    category: Category
    country: str
    education_level: EducationLevel
    funding_type: FundingType
    funding_details: str
    eligibility: str
    application_url: str
    source_url: str
    deadline: AwareDatetime | None
    is_rolling: bool
    submitter_email: str | None
    moderation_note: str | None
    reviewed_at: AwareDatetime | None
    opportunity_id: UUID | None
