"""Tablas ``app_user`` y ``user_role`` en SQLAlchemy Core, sin ORM.

Describen las tablas para consultar y escribir. El esquema (tipos, restricciones y nombres) lo
crea la migración ``0002_users_roles``, que no depende de este archivo.
"""

from sqlalchemy import (
    Boolean,
    Column,
    ForeignKey,
    MetaData,
    PrimaryKeyConstraint,
    Table,
    Text,
    UniqueConstraint,
    Uuid,
    true,
)

from app.shared.types import UTCDateTime

metadata = MetaData()

app_user = Table(
    "app_user",
    metadata,
    Column("id", Uuid, nullable=False),
    Column("email", Text, nullable=False),
    Column("full_name", Text, nullable=False),
    Column("active", Boolean, nullable=False, server_default=true()),
    Column("created_at", UTCDateTime, nullable=False),
    Column("deactivated_at", UTCDateTime, nullable=True),
    PrimaryKeyConstraint("id", name="pk_app_user"),
    UniqueConstraint("email", name="uq_app_user_email"),
)

user_role = Table(
    "user_role",
    metadata,
    Column("user_id", Uuid, ForeignKey("app_user.id", name="fk_user_role_user_id"), nullable=False),
    Column("role", Text, nullable=False),
    PrimaryKeyConstraint("user_id", "role", name="pk_user_role"),
)
