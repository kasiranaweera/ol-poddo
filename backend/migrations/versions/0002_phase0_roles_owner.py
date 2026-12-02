"""Add user role and textbook ownership for Phase 0 stabilization.

Revision ID: 0002_phase0_roles_owner
Revises: 0001_baseline
Create Date: 2026-12-02
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_phase0_roles_owner"
down_revision: Union[str, None] = "0001_baseline"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(
            sa.Column(
                "role",
                sa.String(length=30),
                nullable=False,
                server_default="student",
            )
        )

    # Backfill existing admins to role='admin' (dialect-safe for PostgreSQL & SQLite)
    users_table = sa.table(
        "users",
        sa.column("role", sa.String()),
        sa.column("is_admin", sa.Boolean()),
    )
    op.execute(
        users_table.update()
        .where(users_table.c.is_admin == sa.true())
        .values(role="admin")
    )

    with op.batch_alter_table("textbooks") as batch_op:
        batch_op.add_column(sa.Column("owner_id", sa.Integer(), nullable=True))
        batch_op.create_index("ix_textbooks_owner_id", ["owner_id"])
        batch_op.create_foreign_key(
            "fk_textbooks_owner_id_users",
            "users",
            ["owner_id"],
            ["id"],
        )


def downgrade() -> None:
    with op.batch_alter_table("textbooks") as batch_op:
        batch_op.drop_constraint("fk_textbooks_owner_id_users", type_="foreignkey")
        batch_op.drop_index("ix_textbooks_owner_id")
        batch_op.drop_column("owner_id")

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("role")
