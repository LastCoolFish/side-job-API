"""initial

Revision ID: 0001_themes
Revises: 0000_topics
Create Date: 2026-12-19 21:17:19.976130

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op
from app.db.models.types import Point

# revision identifiers, used by Alembic.
revision: str = "0001_themes"
down_revision: str | Sequence[str] | None = "0000_topics"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "addresses",
        sa.Column("formatted_address", sa.Text(), nullable=False),
        sa.Column("location", Point(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "location IS NULL OR (location[0] BETWEEN -180 AND 180 AND location[1] BETWEEN -90 AND 90)",
            name=op.f("ck_addresses_location"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_addresses")),
    )
    op.create_table(
        "contacts",
        sa.Column("display_name", sa.Text(), nullable=True),
        sa.Column("phone", sa.Text(), nullable=True),
        sa.Column("email", sa.Text(), nullable=True),
        sa.Column("telegram_user_id", sa.BigInteger(), nullable=True),
        sa.Column("telegram_username", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "NULLIF(btrim(phone), '') IS NOT NULL OR NULLIF(btrim(email), '') IS NOT NULL OR telegram_user_id IS NOT NULL OR telegram_username IS NOT NULL",
            name=op.f("ck_contacts_contact_method"),
        ),
        sa.CheckConstraint(
            "telegram_username LIKE '@_%'", name=op.f("ck_contacts_telegram_username")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_contacts")),
    )
    op.create_table(
        "users",
        sa.Column("telegram_id", sa.BigInteger(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
        sa.UniqueConstraint("telegram_id", name=op.f("uq_users_telegram_id")),
    )
    op.create_table(
        "customers",
        sa.Column("contact_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["contact_id"],
            ["contacts.id"],
            name=op.f("fk_customers_contact_id_contacts"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_customers")),
    )
    op.create_table(
        "openrouter_requests",
        sa.Column("chat_id", sa.BigInteger(), nullable=False),
        sa.Column("message_id", sa.BigInteger(), nullable=False),
        sa.Column("input_text", sa.Text(), nullable=False),
        sa.Column("model", sa.Text(), nullable=False),
        sa.Column("prompt_version", sa.Text(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "pending",
                "processing",
                "completed",
                "failed",
                name="openrouter_request_status",
            ),
            nullable=False,
        ),
        sa.Column(
            "response",
            postgresql.JSONB(none_as_null=True, astext_type=sa.Text()),
            nullable=True,
        ),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column(
            "attempts", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("input_tokens", sa.Integer(), nullable=True),
        sa.Column("output_tokens", sa.Integer(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "attempts >= 0", name=op.f("ck_openrouter_requests_attempts")
        ),
        sa.CheckConstraint(
            "input_tokens >= 0", name=op.f("ck_openrouter_requests_input_tokens")
        ),
        sa.CheckConstraint(
            "output_tokens >= 0", name=op.f("ck_openrouter_requests_output_tokens")
        ),
        sa.ForeignKeyConstraint(
            ["chat_id", "message_id"],
            ["telegram_messages.chat_id", "telegram_messages.message_id"],
            name=op.f("fk_openrouter_requests_chat_id_message_id_telegram_messages"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_openrouter_requests")),
    )
    op.create_table(
        "photos",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("data", sa.LargeBinary(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_photos_user_id_users"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_photos")),
        sa.UniqueConstraint("id", "user_id", name=op.f("uq_photos_id_user_id")),
    )
    op.create_table(
        "profiles",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("full_name", sa.Text(), nullable=True),
        sa.Column("age", sa.SmallInteger(), nullable=True),
        sa.Column("phone", sa.Text(), nullable=True),
        sa.Column("home_id", sa.Uuid(), nullable=True),
        sa.CheckConstraint("age > 0", name=op.f("ck_profiles_age")),
        sa.ForeignKeyConstraint(
            ["home_id"], ["addresses.id"], name=op.f("fk_profiles_home_id_addresses")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_profiles_user_id_users"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", name=op.f("pk_profiles")),
    )
    op.create_table(
        "resumes",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("theme_name", sa.Text(), nullable=True),
        sa.Column("experience", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["theme_name"],
            ["themes.name"],
            name=op.f("fk_resumes_theme_name_themes"),
            onupdate="RESTRICT",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_resumes_user_id_users"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_resumes")),
        sa.UniqueConstraint("id", "user_id", name=op.f("uq_resumes_id_user_id")),
    )
    op.create_table(
        "resume_photos",
        sa.Column("resume_id", sa.Uuid(), nullable=False),
        sa.Column("photo_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.CheckConstraint("position >= 0", name=op.f("ck_resume_photos_position")),
        sa.ForeignKeyConstraint(
            ["photo_id", "user_id"],
            ["photos.id", "photos.user_id"],
            name=op.f("fk_resume_photos_photo_id_user_id_photos"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["resume_id", "user_id"],
            ["resumes.id", "resumes.user_id"],
            name=op.f("fk_resume_photos_resume_id_user_id_resumes"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("resume_id", "photo_id", name=op.f("pk_resume_photos")),
        sa.UniqueConstraint(
            "resume_id", "position", name=op.f("uq_resume_photos_resume_id_position")
        ),
    )
    op.create_table(
        "vacancies",
        sa.Column("source_chat_id", sa.BigInteger(), nullable=True),
        sa.Column("source_message_id", sa.BigInteger(), nullable=True),
        sa.Column("customer_id", sa.Uuid(), nullable=False),
        sa.Column("theme_name", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.Enum("active", "inactive", name="vacancy_status"),
            nullable=False,
        ),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("age_min", sa.SmallInteger(), nullable=True),
        sa.Column("age_max", sa.SmallInteger(), nullable=True),
        sa.Column("height_min_cm", sa.SmallInteger(), nullable=True),
        sa.Column("height_max_cm", sa.SmallInteger(), nullable=True),
        sa.Column("clothing_size_min", sa.Integer(), nullable=True),
        sa.Column("clothing_size_max", sa.Integer(), nullable=True),
        sa.Column("gender_requirement", sa.Text(), nullable=True),
        sa.Column("dress_code", sa.Text(), nullable=True),
        sa.Column("conditions", sa.Text(), nullable=True),
        sa.Column("medical_book_required", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "(source_chat_id IS NULL) = (source_message_id IS NULL)",
            name=op.f("ck_vacancies_source_chat_id"),
        ),
        sa.CheckConstraint(
            "age_min > 0 AND age_max > 0 AND age_max >= age_min",
            name=op.f("ck_vacancies_age_min"),
        ),
        sa.CheckConstraint(
            "clothing_size_min > 0 AND clothing_size_max > 0 AND clothing_size_max >= clothing_size_min",
            name=op.f("ck_vacancies_clothing_size_min"),
        ),
        sa.CheckConstraint(
            "height_min_cm > 0 AND height_max_cm > 0 AND height_max_cm >= height_min_cm",
            name=op.f("ck_vacancies_height_min_cm"),
        ),
        sa.ForeignKeyConstraint(
            ["customer_id"],
            ["customers.id"],
            name=op.f("fk_vacancies_customer_id_customers"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["theme_name"],
            ["themes.name"],
            name=op.f("fk_vacancies_theme_name_themes"),
            onupdate="RESTRICT",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["source_chat_id", "source_message_id"],
            ["telegram_messages.chat_id", "telegram_messages.message_id"],
            name=op.f(
                "fk_vacancies_source_chat_id_source_message_id_telegram_messages"
            ),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_vacancies")),
    )
    op.create_table(
        "user_events",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("vacancy_id", sa.Uuid(), nullable=False),
        sa.Column(
            "event_type",
            sa.Enum(
                "vacancy_opened",
                "vacancy_view_ended",
                "contact_opened",
                name="user_event_type",
            ),
            nullable=False,
        ),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "duration_seconds IS NULL OR (event_type = 'vacancy_view_ended' AND duration_seconds >= 0)",
            name=op.f("ck_user_events_duration_seconds"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_user_events_user_id_users"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["vacancy_id"],
            ["vacancies.id"],
            name=op.f("fk_user_events_vacancy_id_vacancies"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_events")),
    )
    op.create_table(
        "vacancy_application_requirements",
        sa.Column("vacancy_id", sa.Uuid(), nullable=False),
        sa.Column("full_name_required", sa.Boolean(), nullable=True),
        sa.Column("age_required", sa.Boolean(), nullable=True),
        sa.Column("phone_required", sa.Boolean(), nullable=True),
        sa.Column("photos_required", sa.Boolean(), nullable=True),
        sa.Column("experience_required", sa.Boolean(), nullable=True),
        sa.Column("keyword", sa.Text(), nullable=True),
        sa.Column("height_required", sa.Boolean(), nullable=True),
        sa.Column("clothing_size_required", sa.Boolean(), nullable=True),
        sa.Column("details", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["vacancy_id"],
            ["vacancies.id"],
            name=op.f("fk_vacancy_application_requirements_vacancy_id_vacancies"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "vacancy_id", name=op.f("pk_vacancy_application_requirements")
        ),
    )
    op.create_table(
        "vacancy_contacts",
        sa.Column("vacancy_id", sa.Uuid(), nullable=False),
        sa.Column("contact_id", sa.Uuid(), nullable=False),
        sa.Column(
            "role",
            sa.Enum("autor", "kontact", name="vacancy_contact_role"),
            nullable=True,
        ),
        sa.ForeignKeyConstraint(
            ["contact_id"],
            ["contacts.id"],
            name=op.f("fk_vacancy_contacts_contact_id_contacts"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["vacancy_id"],
            ["vacancies.id"],
            name=op.f("fk_vacancy_contacts_vacancy_id_vacancies"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "vacancy_id", "contact_id", name=op.f("pk_vacancy_contacts")
        ),
    )
    op.create_table(
        "vacancy_slots",
        sa.Column("vacancy_id", sa.Uuid(), nullable=False),
        sa.Column("address_id", sa.Uuid(), nullable=True),
        sa.Column("work_date", sa.Date(), nullable=True),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("capacity", sa.Integer(), nullable=True),
        sa.Column("hourly_rate", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("shift_rate", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("overtime_rate", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("currency", sa.CHAR(length=3), nullable=True),
        sa.Column("payment_details", sa.Text(), nullable=True),
        sa.Column("payment_type", sa.Text(), nullable=True),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint("capacity > 0", name=op.f("ck_vacancy_slots_capacity")),
        sa.CheckConstraint(
            "ends_at > starts_at", name=op.f("ck_vacancy_slots_ends_at")
        ),
        sa.CheckConstraint(
            "hourly_rate >= 0", name=op.f("ck_vacancy_slots_hourly_rate")
        ),
        sa.CheckConstraint(
            "overtime_rate >= 0", name=op.f("ck_vacancy_slots_overtime_rate")
        ),
        sa.CheckConstraint("shift_rate >= 0", name=op.f("ck_vacancy_slots_shift_rate")),
        sa.ForeignKeyConstraint(
            ["address_id"],
            ["addresses.id"],
            name=op.f("fk_vacancy_slots_address_id_addresses"),
            onupdate="RESTRICT",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["vacancy_id"],
            ["vacancies.id"],
            name=op.f("fk_vacancy_slots_vacancy_id_vacancies"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_vacancy_slots")),
    )
    op.create_table(
        "slot_applications",
        sa.Column("slot_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["slot_id"],
            ["vacancy_slots.id"],
            name=op.f("fk_slot_applications_slot_id_vacancy_slots"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_slot_applications_user_id_users"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "slot_id", "user_id", name=op.f("pk_slot_applications")
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("slot_applications")
    op.drop_table("vacancy_slots")
    op.drop_table("vacancy_contacts")
    op.drop_table("vacancy_application_requirements")
    op.drop_table("user_events")
    op.drop_table("vacancies")
    op.drop_table("resume_photos")
    op.drop_table("resumes")
    op.drop_table("profiles")
    op.drop_table("photos")
    op.drop_table("openrouter_requests")
    op.drop_table("customers")
    op.drop_table("users")
    op.drop_table("contacts")
    op.drop_table("addresses")
    for name in (
        "vacancy_contact_role",
        "user_event_type",
        "vacancy_status",
        "openrouter_request_status",
    ):
        sa.Enum(name=name).drop(op.get_bind(), checkfirst=False)
