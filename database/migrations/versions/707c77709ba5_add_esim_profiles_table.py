"""add esim profiles table

Revision ID: 707c77709ba5
Revises: 1a37b1a06459
Create Date: 2026-12-19 15:18:55.403783

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "707c77709ba5"
down_revision: Union[str, Sequence[str], None] = "1a37b1a06459"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "esim_profiles",
        sa.Column("order_item_id", sa.Uuid(), nullable=False),
        sa.Column("unit_number", sa.Integer(), nullable=False),
        sa.Column("provider_id", sa.Uuid(), nullable=False),
        sa.Column("traveller_id", sa.Uuid(), nullable=True),
        sa.Column("provider_profile_ref", sa.String(180), nullable=True),
        sa.Column("iccid_encrypted", sa.LargeBinary(), nullable=False),
        sa.Column("smdp_address", sa.Text(), nullable=False),
        sa.Column("activation_code_encrypted", sa.LargeBinary(), nullable=False),
        sa.Column("qr_payload_encrypted", sa.LargeBinary(), nullable=True),
        sa.Column(
            "status",
            sa.String(30),
            server_default=sa.text("'allocated'"),
            nullable=False,
        ),
        sa.Column(
            "allocated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),

        sa.CheckConstraint(
            "unit_number > 0",
            name=op.f("ck_esim_profiles_unit_number_positive"),
        ),

        sa.CheckConstraint(
            """
            status IN (
                'allocated',
                'assigned',
                'installed',
                'active',
                'expired',
                'revoked'
            )
            """,
            name=op.f("ck_esim_profiles_valid_esim_profile_status"),
        ),

        sa.CheckConstraint(
            """
            (
                status = 'allocated'
                AND traveller_id IS NULL
            )
            OR
            (
                status IN ('assigned', 'installed', 'active')
                AND traveller_id IS NOT NULL
            )
            OR
            status IN ('expired', 'revoked')
            """,
            name=op.f(
                "ck_esim_profiles_esim_assignment_status_consistency"
            ),
        ),

        sa.ForeignKeyConstraint(
            ["order_item_id"],
            ["app.order_items.id"],
            name=op.f(
                "fk_esim_profiles_order_item_id_order_items"
            ),
            ondelete="RESTRICT",
        ),

        sa.ForeignKeyConstraint(
            ["provider_id"],
            ["app.esim_providers.id"],
            name=op.f(
                "fk_esim_profiles_provider_id_esim_providers"
            ),
            ondelete="RESTRICT",
        ),

        sa.ForeignKeyConstraint(
            ["traveller_id"],
            ["app.travellers.id"],
            name=op.f(
                "fk_esim_profiles_traveller_id_travellers"
            ),
            ondelete="RESTRICT",
        ),

        sa.PrimaryKeyConstraint(
            "id",
            name=op.f("pk_esim_profiles"),
        ),

        sa.UniqueConstraint(
            "order_item_id",
            "unit_number",
            name="uq_esim_profile_order_item_unit",
        ),

        schema="app",
    )

    op.create_index(
        "ix_esim_profiles_provider_id",
        "esim_profiles",
        ["provider_id"],
        unique=False,
        schema="app",
    )

    op.create_index(
        "ix_esim_profiles_traveller_id",
        "esim_profiles",
        ["traveller_id"],
        unique=False,
        schema="app",
    )


def downgrade() -> None:
    op.drop_index(
        "ix_esim_profiles_traveller_id",
        table_name="esim_profiles",
        schema="app",
    )

    op.drop_index(
        "ix_esim_profiles_provider_id",
        table_name="esim_profiles",
        schema="app",
    )

    op.drop_table(
        "esim_profiles",
        schema="app",
    )