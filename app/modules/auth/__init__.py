"""Usuarios y roles: interfaz pública del módulo.

Es lo único que el resto de la aplicación debe importar: el caso de uso, los puertos (con el
evento de auditoría), los roles y los errores. No se exportan el usuario del dominio, los
adaptadores ni nada de infraestructura (SQLAlchemy, FastAPI, PostgreSQL): los adaptadores se
importan de forma explícita desde ``app.modules.auth.adapters`` en el punto donde se ensambla la
aplicación. Importar este paquete no carga ninguna de esas dependencias.
"""

from app.modules.auth.application.user_administration import UserAdministration
from app.modules.auth.domain.errors import (
    AlreadyDeactivated,
    AuthError,
    AuthorizationError,
    DuplicateError,
    EmailAlreadyRegistered,
    InvalidEmail,
    InvalidFullName,
    InvalidInputError,
    InvalidRole,
    LastActiveAdmin,
    LastRole,
    NotAuthorized,
    NotFoundError,
    RepeatedRole,
    RoleAlreadyAssigned,
    RoleNotAssigned,
    RolesRequired,
    StateConflictError,
    UserDeactivated,
    UserNotFound,
)
from app.modules.auth.domain.roles import Role
from app.modules.auth.ports import AuditAction, AuditEvent, AuditPort, UserRepository

__all__ = [
    # Caso de uso.
    "UserAdministration",
    # Puertos y evento de auditoría.
    "AuditAction",
    "AuditEvent",
    "AuditPort",
    "UserRepository",
    # Roles.
    "Role",
    # Errores: la jerarquía y los errores concretos.
    "AuthError",
    "AuthorizationError",
    "DuplicateError",
    "InvalidInputError",
    "NotFoundError",
    "StateConflictError",
    "AlreadyDeactivated",
    "EmailAlreadyRegistered",
    "InvalidEmail",
    "InvalidFullName",
    "InvalidRole",
    "LastActiveAdmin",
    "LastRole",
    "NotAuthorized",
    "RepeatedRole",
    "RoleAlreadyAssigned",
    "RoleNotAssigned",
    "RolesRequired",
    "UserDeactivated",
    "UserNotFound",
]
