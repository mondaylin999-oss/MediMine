"""Optional pgvector column for semantic retrieval (PostgreSQL only; no-op on SQLite).

Revision ID: 0002
Revises: 0001
"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("ALTER TABLE medical_documents ADD COLUMN IF NOT EXISTS embedding_vec vector(1536)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_medical_documents_embedding_vec ON medical_documents "
               "USING hnsw (embedding_vec vector_cosine_ops)")


def downgrade() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return
    op.execute("DROP INDEX IF EXISTS ix_medical_documents_embedding_vec")
    op.execute("ALTER TABLE medical_documents DROP COLUMN IF EXISTS embedding_vec")
