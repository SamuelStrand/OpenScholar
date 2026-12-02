"""Create the private community submissions queue."""

import sqlalchemy as sa
from alembic import op

revision = "20261202_02"
down_revision = "20261202_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "submissions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("status", sa.String(8), server_default="pending", nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("organization", sa.String(180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("category", sa.String(13), nullable=False),
        sa.Column("country", sa.String(100), nullable=False),
        sa.Column("education_level", sa.String(13), nullable=False),
        sa.Column("funding_type", sa.String(16), nullable=False),
        sa.Column("funding_details", sa.Text(), nullable=False),
        sa.Column("eligibility", sa.Text(), nullable=False),
        sa.Column("application_url", sa.String(2083), nullable=False),
        sa.Column("source_url", sa.String(2083), nullable=False),
        sa.Column("deadline", sa.DateTime(timezone=True)),
        sa.Column("is_rolling", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("submitter_email", sa.String(254)),
        sa.Column("moderation_note", sa.Text()),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column(
            "opportunity_id",
            sa.Uuid(),
            sa.ForeignKey("opportunities.id", ondelete="SET NULL"),
        ),
        sa.CheckConstraint("NOT is_rolling OR deadline IS NULL", name="ck_submissions_rolling"),
        sa.CheckConstraint(
            "application_url ~* '^https?://' AND source_url ~* '^https?://'",
            name="ck_submissions_link_protocol",
        ),
        sa.CheckConstraint(
            "(status = 'pending') = (reviewed_at IS NULL)", name="ck_submissions_reviewed"
        ),
        sa.CheckConstraint(
            "opportunity_id IS NULL OR status = 'approved'", name="ck_submissions_published"
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')", name="submissionstatus"
        ),
        sa.CheckConstraint(
            "category IN ('scholarship', 'grant', 'internship', 'exchange', "
            "'fellowship', 'summer_school')",
            name="category",
        ),
        sa.CheckConstraint(
            "education_level IN ('undergraduate', 'graduate', 'doctoral', 'any')",
            name="educationlevel",
        ),
        sa.CheckConstraint(
            "funding_type IN ('fully_funded', 'partially_funded', 'self_funded', 'unspecified')",
            name="fundingtype",
        ),
    )
    op.create_index("ix_submissions_status_created", "submissions", ["status", "created_at"])


def downgrade() -> None:
    op.drop_table("submissions")
