"""alert assignee

Revision ID: 0004
Revises: 0003
Create Date: 2026-02-03

"""
from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("alerts") as batch:
        batch.add_column(sa.Column("assignee", sa.String()))


def downgrade() -> None:
    with op.batch_alter_table("alerts") as batch:
        batch.drop_column("assignee")
