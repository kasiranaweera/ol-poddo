"""Baseline schema covering all existing OL-Poddo tables.

Revision ID: 0001_baseline
Revises:
Create Date: 2026-12-02
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_baseline"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

paper_type_enum = sa.Enum(
    "past_paper",
    "provisional_paper",
    "school_paper",
    "model_paper",
    "other",
    name="papertype",
)
medium_enum = sa.Enum("sinhala", "english", "tamil", name="medium")
resource_category_enum = sa.Enum(
    "mathematics",
    "science",
    "english",
    "sinhala",
    "history",
    "geography",
    "civics",
    "commerce",
    "accounting",
    "economics",
    "islam",
    "buddhism",
    "christianity",
    "hinduism",
    "other",
    name="resourcecategory",
)


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("email", sa.String(length=100), nullable=False),
        sa.Column("hashed_password", sa.String(), nullable=False),
        sa.Column("full_name", sa.String(length=100), nullable=True),
        sa.Column("bio", sa.String(length=500), nullable=True),
        sa.Column("avatar_url", sa.String(length=500), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True, server_default=sa.true()),
        sa.Column("is_verified", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("is_admin", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("last_login", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_username", "users", ["username"], unique=True)
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "grades",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("level", sa.Integer(), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_grades_id", "grades", ["id"])
    op.create_index("ix_grades_name", "grades", ["name"], unique=True)
    op.create_index("ix_grades_level", "grades", ["level"])

    op.create_table(
        "subjects",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("grade_id", sa.Integer(), sa.ForeignKey("grades.id"), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("code", sa.String(length=20), nullable=True),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_subjects_id", "subjects", ["id"])
    op.create_index("ix_subjects_grade_id", "subjects", ["grade_id"])
    op.create_index("ix_subjects_name", "subjects", ["name"])

    op.create_table(
        "verification_tokens",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("token", sa.String(length=255), nullable=False),
        sa.Column("is_used", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_verification_tokens_id", "verification_tokens", ["id"])
    op.create_index("ix_verification_tokens_user_id", "verification_tokens", ["user_id"])
    op.create_index("ix_verification_tokens_token", "verification_tokens", ["token"], unique=True)

    op.create_table(
        "password_reset_tokens",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("token", sa.String(length=255), nullable=False),
        sa.Column("is_used", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_password_reset_tokens_id", "password_reset_tokens", ["id"])
    op.create_index("ix_password_reset_tokens_user_id", "password_reset_tokens", ["user_id"])
    op.create_index("ix_password_reset_tokens_token", "password_reset_tokens", ["token"], unique=True)

    op.create_table(
        "papers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("owner_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("grade_id", sa.Integer(), sa.ForeignKey("grades.id"), nullable=False),
        sa.Column("subject_id", sa.Integer(), sa.ForeignKey("subjects.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("paper_type", paper_type_enum, nullable=False),
        sa.Column("medium", medium_enum, nullable=True),
        sa.Column("exam_year", sa.Integer(), nullable=True),
        sa.Column("google_drive_id", sa.String(length=255), nullable=False),
        sa.Column("google_drive_url", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("is_public", sa.Boolean(), nullable=True, server_default=sa.false()),
    )
    op.create_index("ix_papers_id", "papers", ["id"])
    op.create_index("ix_papers_owner_id", "papers", ["owner_id"])
    op.create_index("ix_papers_grade_id", "papers", ["grade_id"])
    op.create_index("ix_papers_subject_id", "papers", ["subject_id"])
    op.create_index("ix_papers_paper_type", "papers", ["paper_type"])
    op.create_index("ix_papers_medium", "papers", ["medium"])
    op.create_index("ix_papers_created_at", "papers", ["created_at"])

    op.create_table(
        "textbooks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("grade_id", sa.Integer(), sa.ForeignKey("grades.id"), nullable=False),
        sa.Column("subject_id", sa.Integer(), sa.ForeignKey("subjects.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("medium", medium_enum, nullable=True),
        sa.Column("part", sa.String(length=50), nullable=True),
        sa.Column("google_drive_id", sa.String(length=255), nullable=False),
        sa.Column("google_drive_url", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("is_public", sa.Boolean(), nullable=True, server_default=sa.true()),
    )
    op.create_index("ix_textbooks_id", "textbooks", ["id"])
    op.create_index("ix_textbooks_grade_id", "textbooks", ["grade_id"])
    op.create_index("ix_textbooks_subject_id", "textbooks", ["subject_id"])
    op.create_index("ix_textbooks_medium", "textbooks", ["medium"])
    op.create_index("ix_textbooks_created_at", "textbooks", ["created_at"])

    op.create_table(
        "study_notes_documents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("owner_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("grade_id", sa.Integer(), sa.ForeignKey("grades.id"), nullable=False),
        sa.Column("subject_id", sa.Integer(), sa.ForeignKey("subjects.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("medium", medium_enum, nullable=True),
        sa.Column("lesson", sa.String(length=255), nullable=True),
        sa.Column("google_drive_id", sa.String(length=255), nullable=False),
        sa.Column("google_drive_url", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("is_public", sa.Boolean(), nullable=True, server_default=sa.false()),
    )
    op.create_index("ix_study_notes_documents_id", "study_notes_documents", ["id"])
    op.create_index("ix_study_notes_documents_owner_id", "study_notes_documents", ["owner_id"])
    op.create_index("ix_study_notes_documents_grade_id", "study_notes_documents", ["grade_id"])
    op.create_index("ix_study_notes_documents_subject_id", "study_notes_documents", ["subject_id"])
    op.create_index("ix_study_notes_documents_medium", "study_notes_documents", ["medium"])
    op.create_index("ix_study_notes_documents_created_at", "study_notes_documents", ["created_at"])

    op.create_table(
        "resources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("category", resource_category_enum, nullable=False),
        sa.Column("tags", sa.String(length=500), nullable=True),
        sa.Column("is_published", sa.Boolean(), nullable=True, server_default=sa.true()),
        sa.Column("is_featured", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("views", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_resources_id", "resources", ["id"])
    op.create_index("ix_resources_user_id", "resources", ["user_id"])
    op.create_index("ix_resources_category", "resources", ["category"])
    op.create_index("ix_resources_created_at", "resources", ["created_at"])

    op.create_table(
        "resource_likes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("resource_id", sa.Integer(), sa.ForeignKey("resources.id"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_table(
        "resource_comments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("resource_id", sa.Integer(), sa.ForeignKey("resources.id"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )

    op.create_table(
        "notes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("subject", sa.String(length=100), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("is_public", sa.Boolean(), nullable=True, server_default=sa.true()),
        sa.Column("is_featured", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("views", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_table(
        "study_materials",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("note_id", sa.Integer(), sa.ForeignKey("notes.id"), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("file_path", sa.String(length=500), nullable=False),
        sa.Column("file_type", sa.String(length=50), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(), nullable=True),
    )

    op.create_table(
        "forum_posts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("category", sa.String(length=100), nullable=False),
        sa.Column("tags", sa.String(length=500), nullable=True),
        sa.Column("is_pinned", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("is_locked", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("views", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_table(
        "forum_comments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("post_id", sa.Integer(), sa.ForeignKey("forum_posts.id"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("is_solution", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("likes", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )

    op.create_table(
        "questions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("subject", sa.String(length=100), nullable=False),
        sa.Column("difficulty", sa.String(length=20), nullable=True),
        sa.Column("is_answered", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("views", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_table(
        "answers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("question_id", sa.Integer(), sa.ForeignKey("questions.id"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("is_accepted", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("upvotes", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("downvotes", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("answers")
    op.drop_table("questions")
    op.drop_table("forum_comments")
    op.drop_table("forum_posts")
    op.drop_table("study_materials")
    op.drop_table("notes")
    op.drop_table("resource_comments")
    op.drop_table("resource_likes")
    op.drop_table("resources")
    op.drop_table("study_notes_documents")
    op.drop_table("textbooks")
    op.drop_table("papers")
    op.drop_table("password_reset_tokens")
    op.drop_table("verification_tokens")
    op.drop_table("subjects")
    op.drop_table("grades")
    op.drop_table("users")
