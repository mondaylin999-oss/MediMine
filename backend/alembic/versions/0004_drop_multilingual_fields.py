"""drop the unused Myanmar (Burmese) columns and the profile language setting

The interface is English-only, so the API no longer stores or serves Myanmar text or a
preferred_language. Existing values are discarded; there is nothing to backfill.

Revision ID: 0004
Revises: 0003
"""
import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

DROPS = [
    ("symptoms", "name_my"),
    ("conditions", "name_my"),
    ("conditions", "description_my"),
    ("conditions", "next_steps_my"),
    ("medicines", "general_uses_my"),
    ("drug_interactions", "description_my"),
    ("safety_rule_versions", "message_my"),
    ("user_profiles", "preferred_language"),
]


def upgrade() -> None:
    for table, column in DROPS:
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.drop_column(column)


def downgrade() -> None:
    with op.batch_alter_table("symptoms", schema=None) as batch_op:
        batch_op.add_column(sa.Column("name_my", sa.String(length=200), nullable=True))
    with op.batch_alter_table("conditions", schema=None) as batch_op:
        batch_op.add_column(sa.Column("name_my", sa.String(length=200), nullable=True))
        batch_op.add_column(sa.Column("description_my", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("next_steps_my", sa.Text(), nullable=True))
    with op.batch_alter_table("medicines", schema=None) as batch_op:
        batch_op.add_column(sa.Column("general_uses_my", sa.Text(), nullable=True))
    with op.batch_alter_table("drug_interactions", schema=None) as batch_op:
        batch_op.add_column(sa.Column("description_my", sa.Text(), nullable=True))
    with op.batch_alter_table("safety_rule_versions", schema=None) as batch_op:
        batch_op.add_column(sa.Column("message_my", sa.Text(), nullable=True))
    with op.batch_alter_table("user_profiles", schema=None) as batch_op:
        batch_op.add_column(sa.Column("preferred_language", sa.String(length=5), nullable=False,
                                      server_default="en"))
