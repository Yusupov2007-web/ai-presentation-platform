"""Add templates, presentations, slides, and generation_tasks tables

Revision ID: 0002_presentations
Revises: 0001_initial
Create Date: 2026-11-26

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002_presentations"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "templates",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name_uz", sa.String(length=128), nullable=False),
        sa.Column("name_ru", sa.String(length=128), nullable=False),
        sa.Column("name_en", sa.String(length=128), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("description_uz", sa.String(length=256), nullable=False),
        sa.Column("color_palette", sa.JSON(), nullable=False),
        sa.Column("font_family", sa.JSON(), nullable=False),
        sa.Column("preview_image_url", sa.String(length=512), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("is_premium", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_templates_code"), "templates", ["code"], unique=True)

    op.create_table(
        "presentations",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("template_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("title", sa.String(length=256), nullable=False),
        sa.Column("topic", sa.String(length=512), nullable=False),
        sa.Column("presentation_type", sa.String(length=64), nullable=False),
        sa.Column("language", sa.String(length=10), nullable=False),
        sa.Column("slide_count", sa.Integer(), nullable=False),
        sa.Column("slide_aspect_ratio", sa.String(length=16), nullable=False),
        sa.Column("audience_type", sa.String(length=64), nullable=False),
        sa.Column("text_complexity", sa.String(length=32), nullable=False),
        sa.Column("include_images", sa.Boolean(), nullable=False),
        sa.Column("include_charts", sa.Boolean(), nullable=False),
        sa.Column("include_references", sa.Boolean(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("pptx_file_path", sa.String(length=512), nullable=True),
        sa.Column("pdf_file_path", sa.String(length=512), nullable=True),
        sa.Column("outline_data", sa.JSON(), nullable=True),
        sa.Column("ai_provider_used", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["template_id"], ["templates.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_presentations_user_id"), "presentations", ["user_id"], unique=False)

    op.create_table(
        "slides",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("presentation_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("slide_number", sa.Integer(), nullable=False),
        sa.Column("layout_type", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=256), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("bullet_points", sa.JSON(), nullable=False),
        sa.Column("speaker_notes", sa.Text(), nullable=False),
        sa.Column("image_prompt", sa.String(length=512), nullable=True),
        sa.Column("image_url", sa.String(length=512), nullable=True),
        sa.Column("chart_data", sa.JSON(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["presentation_id"], ["presentations.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_slides_presentation_id"), "slides", ["presentation_id"], unique=False)

    op.create_table(
        "generation_tasks",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("target_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("task_type", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("progress_percent", sa.Integer(), nullable=False),
        sa.Column("current_step", sa.String(length=128), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_generation_tasks_target_id"), "generation_tasks", ["target_id"], unique=False)
    op.create_index(op.f("ix_generation_tasks_user_id"), "generation_tasks", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_generation_tasks_user_id"), table_name="generation_tasks")
    op.drop_index(op.f("ix_generation_tasks_target_id"), table_name="generation_tasks")
    op.drop_table("generation_tasks")
    op.drop_index(op.f("ix_slides_presentation_id"), table_name="slides")
    op.drop_table("slides")
    op.drop_index(op.f("ix_presentations_user_id"), table_name="presentations")
    op.drop_table("presentations")
    op.drop_index(op.f("ix_templates_code"), table_name="templates")
    op.drop_table("templates")
