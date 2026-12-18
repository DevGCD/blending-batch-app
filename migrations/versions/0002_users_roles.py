"""Usuarios y roles: tablas ``app_user`` y ``user_role`` (spec F0-04, plan «Cambios de persistencia»).

No importa código de ``app/``: la migración no debe cambiar si el código cambia. Los cinco roles
se escriben aquí a propósito; si el conjunto cambia, será una migración explícita. Sin índices
adicionales a los de las claves y a ``uq_app_user_email``.

Revision ID: 0002_users_roles
Revises: 0001_base
"""

import sqlalchemy as sa
from alembic import op

revision = "0002_users_roles"
down_revision = "0001_base"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "app_user",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("full_name", sa.Text(), nullable=False),
        sa.Column("active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deactivated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_app_user"),
        sa.UniqueConstraint("email", name="uq_app_user_email"),
        sa.CheckConstraint("email = lower(email)", name="ck_app_user_email_lowercase"),
        sa.CheckConstraint("email !~ '\\s'", name="ck_app_user_email_no_whitespace"),
        sa.CheckConstraint("btrim(full_name) <> ''", name="ck_app_user_full_name_not_blank"),
        sa.CheckConstraint(
            "(active AND deactivated_at IS NULL) OR (NOT active AND deactivated_at IS NOT NULL)",
            name="ck_app_user_active_deactivated_at",
        ),
    )
    op.create_table(
        "user_role",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("user_id", "role", name="pk_user_role"),
        sa.ForeignKeyConstraint(["user_id"], ["app_user.id"], name="fk_user_role_user_id"),
        sa.CheckConstraint(
            "role IN ('ADMIN', 'SUPERVISOR', 'FORMULA_ADMIN', 'RELEASE_APPROVER', 'VIEWER')",
            name="ck_user_role_role",
        ),
    )


def downgrade() -> None:
    op.drop_table("user_role")
    op.drop_table("app_user")
