"""Add created_at to issues

Revision ID: 0a5d9bb9c2a1
Revises: a6946c50261c
Create Date: 2026-05-04 15:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "0a5d9bb9c2a1"
down_revision: Union[str, Sequence[str], None] = "a6946c50261c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "issues",
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
    )
    op.alter_column("issues", "created_at", server_default=None)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("issues", "created_at")
