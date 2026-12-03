"""Create the root tenant table."""
from alembic import op
import sqlalchemy as sa

revision = "0001_bootstrap"
down_revision = None


def upgrade():
    op.create_table(
        "teams",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("name", sa.Text(), nullable=False, unique=True),
    )


def downgrade():
    op.drop_table("teams")
