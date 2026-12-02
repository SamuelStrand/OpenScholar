from datetime import datetime
from enum import StrEnum

from sqlalchemy import Boolean, CheckConstraint, DateTime, Enum, Index, String, Text, false
from sqlalchemy.orm import Mapped, mapped_column

from app.apps.opportunities.enums import (
    Category,
    EducationLevel,
    FundingType,
    PublicationStatus,
    VerificationStatus,
)
from app.db.base import Base
from app.db.mixins import IdentityTimestamps


def enum_column(enum_class: type[StrEnum]) -> Enum:
    return Enum(
        enum_class,
        values_callable=lambda members: [member.value for member in members],
        native_enum=False,
        create_constraint=True,
        validate_strings=True,
    )


class Opportunity(IdentityTimestamps, Base):
    __tablename__ = "opportunities"
    __table_args__ = (
        CheckConstraint("slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'", name="ck_opportunities_slug"),
        CheckConstraint("NOT is_rolling OR deadline IS NULL", name="ck_opportunities_rolling"),
        CheckConstraint(
            "(verification_status = 'verified') = (last_verified_at IS NOT NULL)",
            name="ck_opportunities_verification",
        ),
        CheckConstraint(
            "NOT is_demo OR verification_status = 'unverified'", name="ck_opportunities_demo"
        ),
        CheckConstraint(
            "application_url ~* '^https?://' AND source_url ~* '^https?://'",
            name="ck_opportunities_link_protocol",
        ),
        Index("ix_opportunities_visibility_deadline", "publication_status", "deadline"),
        Index("ix_opportunities_visibility_created", "publication_status", "created_at", "id"),
    )

    slug: Mapped[str] = mapped_column(String(160), unique=True)
    title: Mapped[str] = mapped_column(String(200))
    organization: Mapped[str] = mapped_column(String(180))
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[Category] = mapped_column(enum_column(Category), index=True)
    country: Mapped[str] = mapped_column(String(100), index=True)
    education_level: Mapped[EducationLevel] = mapped_column(enum_column(EducationLevel), index=True)
    funding_type: Mapped[FundingType] = mapped_column(enum_column(FundingType), index=True)
    funding_details: Mapped[str] = mapped_column(Text)
    eligibility: Mapped[str] = mapped_column(Text)
    application_url: Mapped[str] = mapped_column(String(2083))
    source_url: Mapped[str] = mapped_column(String(2083))
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    is_rolling: Mapped[bool] = mapped_column(Boolean, server_default=false())
    publication_status: Mapped[PublicationStatus] = mapped_column(
        enum_column(PublicationStatus), server_default=PublicationStatus.DRAFT.value
    )
    verification_status: Mapped[VerificationStatus] = mapped_column(
        enum_column(VerificationStatus), server_default=VerificationStatus.UNVERIFIED.value
    )
    is_demo: Mapped[bool] = mapped_column(Boolean, server_default=false())
    last_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
