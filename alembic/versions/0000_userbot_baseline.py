"""userbot_baseline

Revision ID: 0000_topics
Revises:
Create Date: 2026-12-19 21:23:24.781874

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0000_topics"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "telegram_contacts",
        sa.Column("id", sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column("first_name", sa.Text(), nullable=False),
        sa.Column("last_name", sa.Text(), nullable=True),
        sa.Column("phone", sa.Text(), nullable=True),
        sa.Column("username", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "NULLIF(btrim(phone), '') IS NOT NULL OR username IS NOT NULL",
            name=op.f("ck_telegram_contacts_phone_or_username"),
        ),
        sa.CheckConstraint(
            "btrim(first_name) <> ''", name=op.f("ck_telegram_contacts_first_name")
        ),
        sa.CheckConstraint(
            "username LIKE '@_%' AND username = btrim(username)",
            name=op.f("ck_telegram_contacts_username"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("telegram_contacts_pkey")),
    )
    op.create_table(
        "themes",
        sa.Column("name", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("name", name=op.f("themes_pkey")),
    )
    op.create_table(
        "telegram_sources",
        sa.Column("chat_id", sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column("name", sa.Text(), nullable=True),
        sa.Column("image_url", sa.Text(), nullable=True),
        sa.Column("channel_type", sa.Text(), nullable=True),
        sa.Column(
            "enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False
        ),
        sa.Column("is_accessible", sa.Boolean(), nullable=True),
        sa.Column("access_checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("topic_id", sa.BigInteger()),
        sa.Column(
            "topic_key",
            sa.BigInteger(),
            sa.Computed("COALESCE(topic_id, (0)::bigint)", persisted=True),
            nullable=False,
        ),
        sa.Column("theme_name", sa.Text()),
        sa.ForeignKeyConstraint(
            ["theme_name"], ["themes.name"], name="telegram_sources_theme_name_fkey"
        ),
        sa.CheckConstraint(
            "topic_id IS NULL OR topic_id > 0", name=op.f("ck_source_topic_id")
        ),
        sa.PrimaryKeyConstraint("chat_id", "topic_key", name="telegram_sources_pkey"),
    )
    op.create_table(
        "telegram_messages",
        sa.Column("chat_id", sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column("message_id", sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column("topic_id", sa.BigInteger(), nullable=True),
        sa.Column(
            "topic_key",
            sa.BigInteger(),
            sa.Computed("COALESCE(topic_id, (0)::bigint)", persisted=True),
        ),
        sa.Column("sender_id", sa.BigInteger(), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("text_hash", sa.LargeBinary(), nullable=False),
        sa.CheckConstraint(
            "sender_id IS NOT NULL AND sender_id > 0",
            name=op.f("ck_telegram_messages_sender_id"),
        ),
        sa.ForeignKeyConstraint(
            ["chat_id", "topic_key"],
            ["telegram_sources.chat_id", "telegram_sources.topic_key"],
            name="fk_message_source",
        ),
        sa.PrimaryKeyConstraint(
            "chat_id", "message_id", name=op.f("telegram_messages_pkey")
        ),
    )
    op.create_index(
        op.f("ix_telegram_messages_text_hash"),
        "telegram_messages",
        ["text_hash"],
        unique=False,
    )
    op.create_table(
        "telegram_message_events",
        sa.Column("chat_id", sa.BigInteger(), nullable=False),
        sa.Column("message_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum("edited", "reply", "deleted", name="message_event_kind"),
            nullable=False,
        ),
        sa.Column("event_message_id", sa.BigInteger(), nullable=True),
        sa.Column("actor_id", sa.BigInteger(), nullable=True),
        sa.Column("text", sa.Text(), nullable=True),
        sa.Column(
            "recorded_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("clock_timestamp()"),
            nullable=False,
        ),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "(kind = 'reply') = (event_message_id IS NOT NULL)",
            name=op.f("ck_reply_message_id"),
        ),
        sa.CheckConstraint(
            "kind = 'deleted' OR text IS NOT NULL",
            name=op.f("ck_event_text"),
        ),
        sa.ForeignKeyConstraint(
            ["chat_id", "message_id"],
            ["telegram_messages.chat_id", "telegram_messages.message_id"],
            name=op.f("telegram_message_events_chat_id_message_id_fkey"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("telegram_message_events_pkey")),
        sa.UniqueConstraint(
            "chat_id",
            "event_message_id",
            name="telegram_message_events_chat_id_event_message_id_key",
        ),
    )
    op.create_index(
        "ix_event_history",
        "telegram_message_events",
        ["chat_id", "message_id", "occurred_at"],
        unique=False,
    )
    op.create_index(
        "uq_deleted_message",
        "telegram_message_events",
        ["chat_id", "message_id"],
        unique=True,
        postgresql_where=sa.text("kind = 'deleted'"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        "uq_deleted_message",
        table_name="telegram_message_events",
        postgresql_where=sa.text("kind = 'deleted'"),
    )
    op.drop_index("ix_event_history", table_name="telegram_message_events")
    op.drop_table("telegram_message_events")
    op.drop_index(
        op.f("ix_telegram_messages_text_hash"), table_name="telegram_messages"
    )
    op.drop_table("telegram_messages")
    op.drop_table("telegram_sources")
    op.drop_table("themes")
    op.drop_table("telegram_contacts")

    sa.Enum(name="message_event_kind").drop(op.get_bind(), checkfirst=False)
