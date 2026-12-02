"""Enable Row Level Security (RLS) on all public PostgreSQL tables.

Blocks direct Supabase PostgREST Data API access while allowing backend
FastAPI connections via the PostgreSQL role.

Revision ID: 0003_enable_rls
Revises: 0002_phase0_roles_owner
Create Date: 2026-12-02
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0003_enable_rls"
down_revision: Union[str, None] = "0002_phase0_roles_owner"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLES = [
    "alembic_version",
    "users",
    "verification_tokens",
    "password_reset_tokens",
    "grades",
    "subjects",
    "papers",
    "textbooks",
    "study_notes_documents",
    "resources",
    "resource_likes",
    "resource_comments",
    "notes",
    "study_materials",
    "forum_posts",
    "forum_comments",
    "questions",
    "answers",
]


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    for table in TABLES:
        op.execute(f'ALTER TABLE public."{table}" ENABLE ROW LEVEL SECURITY;')


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    for table in TABLES:
        op.execute(f'ALTER TABLE public."{table}" DISABLE ROW LEVEL SECURITY;')
