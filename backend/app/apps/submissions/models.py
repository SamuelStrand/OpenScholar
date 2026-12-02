from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, String, Text, false
from sqlalchemy.orm import Mapped, mapped_column

from app.apps.opportunities.enums import Category, EducationLevel, FundingType
from app.apps.opportunities.models import enum_column
from app.apps.submissions.enums import SubmissionStatus
from app.db.base import Base
from app.db.mixins import IdentityTimestamps


class Submission(IdentityTimestamps, Base):
    """A community proposal. Contact details and notes are private to moderators."""

    __tablename__ = "submissions"
    __table_args__ = (
        CheckConstraint("NOT is_rolling OR deadline IS NULL", name="ck_submissions_rolling"),
        CheckConstraint(
            "application_url ~* '^https?://' AND source_url ~* '^https?://'",
            name="ck_submissions_link_protocol",
        ),
        CheckConstraint(
            "(status = 'pending') = (reviewed_at IS NULL)", name="ck_submissions_reviewed"
        ),
        CheckConstraint(
            "opportunity_id IS NULL OR status = 'approved'", name="ck_submissions_published"
        ),
        Index("ix_submissions_status_created", "status", "created_at"),
    )

    status: Mapped[SubmissionStatus] = mapped_column(
        enum_column(SubmissionStatus), server_default=SubmissionStatus.PENDING.value
    )
    title: Mapped[str] = mapped_column(String(200))
    organization: Mapped[str] = mapped_column(String(180))
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[Category] = mapped_column(enum_column(Category))
    country: Mapped[str] = mapped_column(String(100))
    education_level: Mapped[EducationLevel] = mapped_column(enum_column(EducationLevel))
    funding_type: Mapped[FundingType] = mapped_column(enum_column(FundingType))
    funding_details: Mapped[str] = mapped_column(Text)
    eligibility: Mapped[str] = mapped_column(Text)
    application_url: Mapped[str] = mapped_column(String(2083))
    source_url: Mapped[str] = mapped_column(String(2083))
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    is_rolling: Mapped[bool] = mapped_column(Boolean, server_default=false())
    submitter_email: Mapped[str | None] = mapped_column(String(254))
    moderation_note: Mapped[str | None] = mapped_column(Text)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    opportunity_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("opportunities.id", ondelete="SET NULL")
    )
