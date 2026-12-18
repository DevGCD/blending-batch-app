"""Lo que el módulo de usuarios y roles necesita de fuera: persistencia y auditoría."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Protocol
from uuid import UUID

from app.modules.auth.domain.roles import Role
from app.modules.auth.domain.user import User


class UserRepository(Protocol):
    """Usuarios y sus roles. No borra usuarios y ningún método confirma ni revierte."""

    def lock_administration(self) -> None:
        """Serializa las operaciones de administración hasta el fin de la transacción."""
        ...

    def get(self, user_id: UUID) -> User | None: ...

    def find_by_email(self, email: str) -> User | None:
        """Busca por el correo ya normalizado."""
        ...

    def count_active_admins(self) -> int: ...

    def add(self, user: User) -> None:
        """Inserta el usuario y sus roles. Un correo repetido: EmailAlreadyRegistered."""
        ...

    def mark_deactivated(self, user_id: UUID, at: datetime) -> None: ...

    def add_role(self, user_id: UUID, role: Role) -> None: ...

    def remove_role(self, user_id: UUID, role: Role) -> None: ...


class AuditAction(StrEnum):
    USER_CREATED = "USER_CREATED"
    USER_DEACTIVATED = "USER_DEACTIVATED"
    ROLE_ASSIGNED = "ROLE_ASSIGNED"
    ROLE_REMOVED = "ROLE_REMOVED"


@dataclass(frozen=True, slots=True)
class AuditEvent:
    """Un cambio aplicado.

    `old_value` y `new_value` son estructuras JSON. Se guardan como copia de solo
    lectura: los diccionarios, como `MappingProxyType`, y las listas, como tuplas.
    Quien las serialice tiene que convertirlas.
    """

    actor_id: UUID | None  # None queda reservado al actor «sistema» (F0-05).
    at: datetime
    action: AuditAction
    entity: str
    entity_id: UUID
    old_value: Mapping[str, object] | None
    new_value: Mapping[str, object] | None
    reason: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "old_value", _read_only(self.old_value))
        object.__setattr__(self, "new_value", _read_only(self.new_value))


def _read_only(value):
    if isinstance(value, Mapping):
        return MappingProxyType({key: _read_only(item) for key, item in value.items()})
    if isinstance(value, list | tuple):
        return tuple(_read_only(item) for item in value)
    if value is None or isinstance(value, str | int | float):
        return value
    raise TypeError("El valor de auditoría debe ser una estructura JSON.")


class AuditPort(Protocol):
    def record(self, event: AuditEvent) -> None:
        """Registra el evento dentro de la transacción en curso; si falla, lanza."""
        ...
