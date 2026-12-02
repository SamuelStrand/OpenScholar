"""Create the opportunities catalog."""

import sqlalchemy as sa
from alembic import op

revision = "20261202_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "opportunities",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("slug", sa.String(160), nullable=False, unique=True),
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
        sa.Column("publication_status", sa.String(9), server_default="draft", nullable=False),
        sa.Column(
            "verification_status", sa.String(10), server_default="unverified", nullable=False
        ),
        sa.Column("is_demo", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("last_verified_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'", name="ck_opportunities_slug"),
        sa.CheckConstraint("NOT is_rolling OR deadline IS NULL", name="ck_opportunities_rolling"),
        sa.CheckConstraint(
            "(verification_status = 'verified') = (last_verified_at IS NOT NULL)",
            name="ck_opportunities_verification",
        ),
        sa.CheckConstraint(
            "NOT is_demo OR verification_status = 'unverified'", name="ck_opportunities_demo"
        ),
        sa.CheckConstraint(
            "application_url ~* '^https?://' AND source_url ~* '^https?://'",
            name="ck_opportunities_link_protocol",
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
        sa.CheckConstraint(
            "publication_status IN ('draft', 'published', 'archived')", name="publicationstatus"
        ),
        sa.CheckConstraint(
            "verification_status IN ('unverified', 'verified')", name="verificationstatus"
        ),
    )
    for field in ("category", "country", "education_level", "funding_type"):
        op.create_index(f"ix_opportunities_{field}", "opportunities", [field])
    op.create_index(
        "ix_opportunities_visibility_deadline", "opportunities", ["publication_status", "deadline"]
    )
    op.create_index(
        "ix_opportunities_visibility_created",
        "opportunities",
        ["publication_status", "created_at", "id"],
    )


def downgrade() -> None:
    op.drop_table("opportunities")
