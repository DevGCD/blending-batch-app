"""Dobles de los puertos de usuarios y roles, para pruebas sin base de datos."""

import threading
from dataclasses import replace
from datetime import datetime
from uuid import UUID

from app.modules.auth.domain.errors import EmailAlreadyRegistered, UserNotFound
from app.modules.auth.domain.roles import Role
from app.modules.auth.domain.user import User
from app.modules.auth.ports import AuditEvent


class InMemoryUserRepository:
    """Repositorio en memoria. No tiene transacciones: nada se revierte."""

    def __init__(self):
        self._users: dict[UUID, User] = {}

    def lock_administration(self) -> None:
        pass

    def get(self, user_id: UUID) -> User | None:
        return self._users.get(user_id)

    def find_by_email(self, email: str) -> User | None:
        return next((u for u in self._users.values() if u.email == email), None)

    def count_active_admins(self) -> int:
        return sum(u.is_administrator for u in self._users.values())

    def add(self, user: User) -> None:
        if self.find_by_email(user.email) is not None:
            raise EmailAlreadyRegistered()
        if user.id in self._users:
            # La clave primaria de la base tampoco lo permitiría.
            raise ValueError("Identificador repetido.")
        self._users[user.id] = user

    def mark_deactivated(self, user_id: UUID, at: datetime) -> None:
        self._users[user_id] = replace(self._existing(user_id), deactivated_at=at)

    def add_role(self, user_id: UUID, role: Role) -> None:
        user = self._existing(user_id)
        self._users[user_id] = replace(user, roles=user.roles | {role})

    def remove_role(self, user_id: UUID, role: Role) -> None:
        user = self._existing(user_id)
        self._users[user_id] = replace(user, roles=user.roles - {role})

    def _existing(self, user_id: UUID) -> User:
        user = self._users.get(user_id)
        if user is None:
            raise UserNotFound()
        return user


class RecordingAudit:
    """Guarda los eventos en el orden en que llegan."""

    def __init__(self):
        self.events: list[AuditEvent] = []

    def record(self, event: AuditEvent) -> None:
        self.events.append(event)


class AuditFailure(Exception):
    """Fallo provocado por FailingAudit."""


class FailingAudit:
    """Falla siempre, sin guardar nada."""

    def record(self, event: AuditEvent) -> None:
        raise AuditFailure()


class BlockingAudit:
    """Detiene `record` hasta que se llame a `release`.

    Ninguna espera es indefinida: pasado `timeout` se lanza TimeoutError. Quien
    lo use debe llamar a `release` en un `finally`.
    """

    def __init__(self, timeout: float = 10.0):
        self.events: list[AuditEvent] = []
        self._timeout = timeout
        self._blocked = threading.Event()
        self._released = threading.Event()

    def record(self, event: AuditEvent) -> None:
        self._blocked.set()
        if not self._released.wait(self._timeout):
            raise TimeoutError("Nadie liberó la auditoría bloqueada.")
        self.events.append(event)

    def wait_until_blocked(self) -> None:
        if not self._blocked.wait(self._timeout):
            raise TimeoutError("Nadie llegó a la auditoría bloqueante.")

    def release(self) -> None:
        self._released.set()
