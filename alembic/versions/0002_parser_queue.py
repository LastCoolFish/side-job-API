"""parser_queue

Revision ID: 0002_parser
Revises: 0001_themes
Create Date: 2026-12-19 22:20:39.939853

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002_parser"
down_revision: str | Sequence[str] | None = "0001_themes"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "openrouter_rate_limit",
        sa.Column(
            "singleton", sa.Boolean(), server_default=sa.text("true"), nullable=False
        ),
        sa.Column("day_utc", sa.Date(), nullable=True),
        sa.Column(
            "daily_count", sa.BigInteger(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column(
            "recent",
            postgresql.ARRAY(sa.DateTime(timezone=True)),
            server_default=sa.text("'{}'::timestamptz[]"),
            nullable=False,
        ),
        sa.Column("blocked_until", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "daily_count >= 0", name=op.f("ck_openrouter_rate_limit_daily_count")
        ),
        sa.CheckConstraint(
            "singleton = true", name=op.f("ck_openrouter_rate_limit_singleton")
        ),
        sa.PrimaryKeyConstraint("singleton", name=op.f("pk_openrouter_rate_limit")),
    )
    op.execute(
        "INSERT INTO openrouter_rate_limit (singleton) VALUES (TRUE) ON CONFLICT DO NOTHING"
    )
    op.add_column(
        "openrouter_requests", sa.Column("event_id", sa.Uuid(), nullable=True)
    )
    op.add_column(
        "openrouter_requests",
        sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.execute("""
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM openrouter_requests
                GROUP BY chat_id, message_id, event_id
                HAVING count(*) > 1
            ) THEN
                RAISE EXCEPTION 'Duplicate message versions in openrouter_requests. '
                    'Resolve duplicate (chat_id, message_id, event_id) groups before retrying. '
                    'Existing requests have NULL event_id.';
            END IF;
        END $$;
    """)
    op.create_index(
        op.f("ix_openrouter_requests_status_created_at"),
        "openrouter_requests",
        ["status", "created_at"],
        unique=False,
    )
    op.create_unique_constraint(
        op.f("uq_openrouter_requests_chat_id_message_id_event_id"),
        "openrouter_requests",
        ["chat_id", "message_id", "event_id"],
        postgresql_nulls_not_distinct=True,
    )
    op.create_foreign_key(
        op.f("fk_openrouter_requests_event_id_telegram_message_events"),
        "openrouter_requests",
        "telegram_message_events",
        ["event_id"],
        ["id"],
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        op.f("fk_openrouter_requests_event_id_telegram_message_events"),
        "openrouter_requests",
        type_="foreignkey",
    )
    op.drop_constraint(
        op.f("uq_openrouter_requests_chat_id_message_id_event_id"),
        "openrouter_requests",
        type_="unique",
    )
    op.drop_index(
        op.f("ix_openrouter_requests_status_created_at"),
        table_name="openrouter_requests",
    )
    op.drop_column("openrouter_requests", "next_attempt_at")
    op.drop_column("openrouter_requests", "event_id")
    op.drop_table("openrouter_rate_limit")
