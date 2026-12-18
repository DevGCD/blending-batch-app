"""Usuario: alta, nombre y transiciones de estado.

El usuario es inmutable: cada transición devuelve uno nuevo y deja el original
como estaba. Las reglas que necesitan conocer a otros usuarios (correo único,
último administrador activo) no están aquí, sino en el caso de uso.
"""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import datetime
from uuid import UUID

from app.modules.auth.domain.email import normalize_email
from app.modules.auth.domain.errors import (
    AlreadyDeactivated,
    InvalidFullName,
    InvalidRole,
    LastRole,
    RepeatedRole,
    RoleAlreadyAssigned,
    RoleNotAssigned,
    RolesRequired,
    UserDeactivated,
)
from app.modules.auth.domain.roles import Role

_MAX_FULL_NAME = 200


def normalize_full_name(text: object) -> str:
    """Quita los espacios exteriores y exige de 1 a 200 puntos de código."""
    if not isinstance(text, str):
        raise InvalidFullName()
    name = text.strip()
    if not 1 <= len(name) <= _MAX_FULL_NAME:
        raise InvalidFullName()
    return name


@dataclass(frozen=True, slots=True)
class User:
    """El constructor reconstruye datos ya válidos y no los revalida.

    El alta de un usuario nuevo, con sus validaciones, es `register`.
    """

    id: UUID
    email: str
    full_name: str
    roles: frozenset[Role]
    created_at: datetime
    deactivated_at: datetime | None = None

    def __post_init__(self) -> None:
        # Copia propia: cambiar la colección recibida no cambia al usuario.
        object.__setattr__(self, "roles", frozenset(self.roles))

    @classmethod
    def register(
        cls,
        *,
        user_id: UUID,
        email: str,
        full_name: str,
        roles: Iterable[str],
        now: datetime,
    ) -> "User":
        """Usuario nuevo y activo. Valida, por este orden, correo, nombre y roles."""
        return cls(
            id=user_id,
            email=normalize_email(email),
            full_name=normalize_full_name(full_name),
            roles=_initial_roles(roles),
            created_at=now,
        )

    @property
    def active(self) -> bool:
        return self.deactivated_at is None

    @property
    def is_administrator(self) -> bool:
        """Activo y con el rol ADMIN."""
        return self.active and Role.ADMIN in self.roles

    def deactivated(self, at: datetime) -> "User":
        if not self.active:
            raise AlreadyDeactivated()
        return replace(self, deactivated_at=at)

    def with_role(self, role: Role | str) -> "User":
        role = Role.parse(role)
        if not self.active:
            raise UserDeactivated()
        if role in self.roles:
            raise RoleAlreadyAssigned()
        return replace(self, roles=self.roles | {role})

    def without_role(self, role: Role | str) -> "User":
        role = Role.parse(role)
        if not self.active:
            raise UserDeactivated()
        if role not in self.roles:
            raise RoleNotAssigned()
        if len(self.roles) == 1:
            raise LastRole()
        return replace(self, roles=self.roles - {role})


def _initial_roles(texts: Iterable[str]) -> frozenset[Role]:
    # Un texto suelto no es una lista de roles.
    if isinstance(texts, str):
        raise InvalidRole()
    roles = [Role.parse(text) for text in texts]
    if not roles:
        raise RolesRequired()
    if len(set(roles)) != len(roles):
        raise RepeatedRole()
    return frozenset(roles)
