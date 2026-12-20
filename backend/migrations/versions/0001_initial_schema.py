"""Initial persistence schema for Bot API observations."""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("channels",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("telegram_id", sa.BigInteger(), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("username", sa.String(255), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("telegram_id", name="uq_channels_telegram_id"))
    op.create_index("ix_channels_telegram_id", "channels", ["telegram_id"], unique=True)

    op.create_table("channel_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("channel_id", sa.Integer(), sa.ForeignKey("channels.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subscriber_count", sa.Integer(), nullable=False),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source", sa.String(32), nullable=False, server_default="bot_api"))
    op.create_index("ix_channel_snapshots_channel_id", "channel_snapshots", ["channel_id"])
    op.create_index("ix_channel_snapshots_captured_at", "channel_snapshots", ["captured_at"])

    op.create_table("posts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("channel_id", sa.Integer(), sa.ForeignKey("channels.id", ondelete="CASCADE"), nullable=False),
        sa.Column("message_id", sa.BigInteger(), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("text", sa.Text(), nullable=True),
        sa.Column("media_type", sa.String(32), nullable=False, server_default="text"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("channel_id", "message_id", name="uq_post_channel_message"))
    op.create_index("ix_posts_channel_id", "posts", ["channel_id"])
    op.create_index("ix_posts_published_at", "posts", ["published_at"])

    op.create_table("post_reaction_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("post_id", sa.Integer(), sa.ForeignKey("posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("emoji", sa.String(32), nullable=False),
        sa.Column("count", sa.Integer(), nullable=False),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("post_id", "emoji", "captured_at", name="uq_post_reaction_snapshot"))
    op.create_index("ix_post_reaction_snapshots_post_id", "post_reaction_snapshots", ["post_id"])
    op.create_index("ix_post_reaction_snapshots_captured_at", "post_reaction_snapshots", ["captured_at"])

    op.create_table("processed_updates",
        sa.Column("update_id", sa.BigInteger(), primary_key=True),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=False))


def downgrade() -> None:
    op.drop_table("processed_updates")
    op.drop_index("ix_post_reaction_snapshots_captured_at", table_name="post_reaction_snapshots")
    op.drop_index("ix_post_reaction_snapshots_post_id", table_name="post_reaction_snapshots")
    op.drop_table("post_reaction_snapshots")
    op.drop_index("ix_posts_published_at", table_name="posts")
    op.drop_index("ix_posts_channel_id", table_name="posts")
    op.drop_table("posts")
    op.drop_index("ix_channel_snapshots_captured_at", table_name="channel_snapshots")
    op.drop_index("ix_channel_snapshots_channel_id", table_name="channel_snapshots")
    op.drop_table("channel_snapshots")
    op.drop_index("ix_channels_telegram_id", table_name="channels")
    op.drop_table("channels")
