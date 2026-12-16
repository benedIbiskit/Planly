import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "subscriptions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("service_name", sa.String(255), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("next_payment_date", sa.Date, nullable=False),
        sa.CheckConstraint("amount >= 0", name="ck_subscriptions_amount_nonnegative"),
    )


def downgrade() -> None:
    op.drop_table("subscriptions")
