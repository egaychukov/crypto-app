"""added snapshot_id column to coins_by_max_cap

Revision ID: 2ce8a0bb573f
Revises: f0e87d82dbf4
Create Date: 2026-06-10 12:16:40.692526

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2ce8a0bb573f'
down_revision: Union[str, Sequence[str], None] = 'f0e87d82dbf4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('coins_by_max_cap', sa.Column('snapshot_id', sa.Integer(), nullable=False))
    op.drop_constraint("coins_by_max_cap_pkey", "coins_by_max_cap", type_="primary")
    op.create_primary_key("coins_by_max_cap_pkey", "coins_by_max_cap", ["snapshot_id", "id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("coins_by_max_cap_pkey", "coins_by_max_cap", type_="primary")
    op.create_primary_key("coins_by_max_cap_pkey", "coins_by_max_cap", ["id"])
    op.drop_column('coins_by_max_cap', 'snapshot_id')
