"""analysis idempotency, medicine-safety snapshot, and result feedback

Revision ID: 0003
Revises: 0002
"""
import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("assessment_results", schema=None) as batch_op:
        batch_op.add_column(sa.Column("facts_hash", sa.String(length=64), nullable=True))
        batch_op.add_column(sa.Column("medicine_safety", sa.JSON(), nullable=True))
        batch_op.create_index(batch_op.f("ix_assessment_results_facts_hash"), ["facts_hash"], unique=False)

    op.create_table(
        "assessment_feedback",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("assessment_id", sa.Uuid(), nullable=False),
        sa.Column("result_id", sa.Uuid(), nullable=True),
        sa.Column("user_id", sa.Uuid(), nullable=True),
        sa.Column("helpful", sa.Boolean(), nullable=False),
        sa.Column("reason", sa.String(length=40), nullable=True),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("outcome", sa.String(length=30), nullable=True),
        sa.Column("engine_versions", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["assessment_id"], ["assessments.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["result_id"], ["assessment_results.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("assessment_feedback", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_assessment_feedback_assessment_id"), ["assessment_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_assessment_feedback_result_id"), ["result_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_assessment_feedback_user_id"), ["user_id"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("assessment_feedback", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_assessment_feedback_user_id"))
        batch_op.drop_index(batch_op.f("ix_assessment_feedback_result_id"))
        batch_op.drop_index(batch_op.f("ix_assessment_feedback_assessment_id"))
    op.drop_table("assessment_feedback")

    with op.batch_alter_table("assessment_results", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_assessment_results_facts_hash"))
        batch_op.drop_column("medicine_safety")
        batch_op.drop_column("facts_hash")
