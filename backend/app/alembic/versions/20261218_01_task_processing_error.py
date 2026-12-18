"""add processing_error to task

Revision ID: 20261218_01
Revises: 20261029_01
Create Date: 2026-12-18 00:00:00.000000

Stores the last processing failure so the task page can show the reason.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261218_01"
down_revision: Union[str, None] = "20261029_01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("task", sa.Column("processing_error", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("task", "processing_error")
