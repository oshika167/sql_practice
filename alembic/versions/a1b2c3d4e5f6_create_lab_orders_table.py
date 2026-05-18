"""create lab_orders table

Revision ID: a1b2c3d4e5f6
Revises: 53286124516c
Create Date: 2026-05-18 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "53286124516c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "lab_orders",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("order_code", sa.String(length=32), nullable=False),
        sa.Column("encounter_id", sa.Integer(), nullable=False),
        sa.Column("order_time", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["encounter_id"],
            ["encounters.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_lab_orders_order_code",
        "lab_orders",
        ["order_code"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_lab_orders_order_code", table_name="lab_orders")
    op.drop_table("lab_orders")
