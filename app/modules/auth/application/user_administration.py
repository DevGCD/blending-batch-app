"""Administración de usuarios: arranque común, alta, desactivación y roles.

El caso de uso no confirma ni revierte: la transacción es de quien lo invoca.
Lo que lance un puerto, incluida la auditoría, llega a quien llama sin cambios.
"""

from collections.abc import Callable
from datetime import datetime
from uuid import UUID, uuid4

from app.modules.auth.domain.errors import (
    EmailAlreadyRegistered,
    LastActiveAdmin,
    NotAuthorized,
    UserNotFound,
)
from app.modules.auth.domain.roles import Role
from app.modules.auth.domain.user import User
from app.modules.auth.ports import AuditAction, AuditEvent, AuditPort, UserRepository
from app.shared.clock import Clock


class UserAdministration:
    def __init__(
        self,
        users: UserRepository,
        audit: AuditPort,
        clock: Clock,
        new_id: Callable[[], UUID] = uuid4,
    ) -> None:
        self._users = users
        self._audit = audit
        self._clock = clock
        self._new_id = new_id

    def create_user(
        self,
        actor_id: UUID,
        email: str,
        full_name: str,
        roles: list[str],
        reason: str | None = None,
    ) -> User:
        """Crea un usuario activo. Orden (PL-1): autor, entradas, duplicado."""
        now, reason = self._begin(actor_id, reason)

        user = User.register(
            user_id=self._new_id(), email=email, full_name=full_name, roles=roles, now=now
        )
        if self._users.find_by_email(user.email) is not None:
            raise EmailAlreadyRegistered()

        self._users.add(user)
        self._audit.record(
            AuditEvent(
                actor_id=actor_id,
                at=now,
                action=AuditAction.USER_CREATED,
                entity="app_user",
                entity_id=user.id,
                old_value=None,
                new_value={
                    "email": user.email,
                    "full_name": user.full_name,
                    "active": True,
                    "roles": sorted(role.value for role in user.roles),
                },
                reason=reason,
            )
        )
        return user

    def deactivate_user(
        self, actor_id: UUID, user_id: UUID, reason: str | None = None
    ) -> User:
        """Desactiva un usuario. Orden (PL-1): autor, destino, estado, último ADMIN."""
        now, reason = self._begin(actor_id, reason)

        target = self._get_target(user_id)
        deactivated = target.deactivated(now)  # AlreadyDeactivated
        if target.is_administrator and self._users.count_active_admins() == 1:
            raise LastActiveAdmin()

        self._users.mark_deactivated(user_id, now)
        self._audit.record(
            AuditEvent(
                actor_id=actor_id,
                at=now,
                action=AuditAction.USER_DEACTIVATED,
                entity="app_user",
                entity_id=user_id,
                old_value={"active": True},
                new_value={"active": False},
                reason=reason,
            )
        )
        return deactivated

    def assign_role(
        self, actor_id: UUID, user_id: UUID, role: str, reason: str | None = None
    ) -> User:
        """Asigna un rol. Orden (PL-1): autor, rol, destino, desactivado, repetido."""
        now, reason = self._begin(actor_id, reason)
        parsed = Role.parse(role)  # InvalidRole

        target = self._get_target(user_id)
        updated = target.with_role(parsed)  # UserDeactivated, RoleAlreadyAssigned

        self._users.add_role(user_id, parsed)
        self._record_roles(actor_id, now, AuditAction.ROLE_ASSIGNED, target, updated, reason)
        return updated

    def remove_role(
        self, actor_id: UUID, user_id: UUID, role: str, reason: str | None = None
    ) -> User:
        """Retira un rol. Orden (PL-1): autor, rol, destino, desactivado, no asignado,
        último rol, último ADMIN."""
        now, reason = self._begin(actor_id, reason)
        parsed = Role.parse(role)  # InvalidRole

        target = self._get_target(user_id)
        updated = target.without_role(parsed)  # UserDeactivated, RoleNotAssigned, LastRole
        if (
            parsed is Role.ADMIN
            and target.is_administrator
            and self._users.count_active_admins() == 1
        ):
            raise LastActiveAdmin()

        self._users.remove_role(user_id, parsed)
        self._record_roles(actor_id, now, AuditAction.ROLE_REMOVED, target, updated, reason)
        return updated

    def _get_target(self, user_id: UUID) -> User:
        target = self._users.get(user_id)
        if target is None:
            raise UserNotFound()
        return target

    def _record_roles(
        self,
        actor_id: UUID,
        now: datetime,
        action: AuditAction,
        before: User,
        after: User,
        reason: str | None,
    ) -> None:
        self._audit.record(
            AuditEvent(
                actor_id=actor_id,
                at=now,
                action=action,
                entity="user_role",
                entity_id=before.id,
                old_value={"roles": sorted(role.value for role in before.roles)},
                new_value={"roles": sorted(role.value for role in after.roles)},
                reason=reason,
            )
        )

    def _begin(self, actor_id: UUID, reason: str | None) -> tuple[datetime, str | None]:
        """Arranque común: candado, autor y un único instante; normaliza el motivo."""
        self._users.lock_administration()
        self._require_administrator(actor_id)
        now = self._clock.now()
        return now, _normalize_reason(reason)

    def _require_administrator(self, actor_id: UUID) -> User:
        """El autor debe existir, estar activo y tener ADMIN; el error es el mismo."""
        actor = self._users.get(actor_id)
        if actor is None or not actor.is_administrator:
            raise NotAuthorized()
        return actor


def _normalize_reason(reason: str | None) -> str | None:
    """Recorta el motivo; el vacío es ausencia. No convierte otros tipos."""
    if reason is None:
        return None
    if not isinstance(reason, str):
        raise TypeError("El motivo debe ser texto.")
    return reason.strip() or None
