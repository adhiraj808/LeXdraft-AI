"""AI usage log, runtime settings, draft language and engine

Revision ID: 005
Revises: a8808d0796ef
Create Date: 2026-12-29 00:00:00.000000
"""
import sqlalchemy as sa
from alembic import op

revision = "005"
down_revision = "a8808d0796ef"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "app_settings",
        sa.Column("key", sa.String(length=50), primary_key=True),
        sa.Column("value", sa.JSON(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_table(
        "ai_usage",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("task", sa.String(length=20), nullable=False),
        sa.Column("engine", sa.String(length=20), nullable=False),
        sa.Column("provider", sa.String(length=30), nullable=False),
        sa.Column("model", sa.String(length=150), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=False),
        sa.Column("tokens", sa.Integer(), nullable=True),
        sa.Column("language", sa.String(length=10), nullable=True),
        sa.Column("final", sa.Boolean(), nullable=False),
    )
    op.create_index("ix_ai_usage_created_at", "ai_usage", ["created_at"])
    op.create_index("ix_ai_usage_user_id", "ai_usage", ["user_id"])
    op.add_column("cases", sa.Column("draft_language", sa.String(length=5), nullable=False, server_default="en"))
    op.add_column("cases", sa.Column("engine", sa.String(length=100), nullable=True))
    op.add_column("chat_history", sa.Column("to_verify", sa.JSON(), nullable=True))
    # Added by 004 and dropped again by 76d787e988ba, together with this index.
    op.add_column("drafts", sa.Column("review_notes", sa.JSON(), nullable=True))
    op.add_column("drafts", sa.Column("to_complete", sa.JSON(), nullable=True))
    op.create_index("ix_cases_user_id", "cases", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_cases_user_id", table_name="cases")
    op.drop_column("drafts", "to_complete")
    op.drop_column("drafts", "review_notes")
    op.drop_column("chat_history", "to_verify")
    op.drop_column("cases", "engine")
    op.drop_column("cases", "draft_language")
    op.drop_index("ix_ai_usage_user_id", table_name="ai_usage")
    op.drop_index("ix_ai_usage_created_at", table_name="ai_usage")
    op.drop_table("ai_usage")
    op.drop_table("app_settings")
