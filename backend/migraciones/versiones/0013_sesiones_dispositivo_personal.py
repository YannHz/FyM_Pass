"""permite sesiones persistentes elegidas al iniciar sesion"""

from alembic import op
import sqlalchemy as sa


revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "sesiones_acceso",
        sa.Column("mantener_sesion", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade():
    op.drop_column("sesiones_acceso", "mantener_sesion")
