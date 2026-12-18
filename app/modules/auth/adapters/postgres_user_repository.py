"""Repositorio de usuarios sobre una sesión de SQLAlchemy (sentencias de Core, sin ORM).

Nunca confirma ni revierte: la transacción es de quien creó la sesión. Las restricciones de la
base son inmediatas, así que una violación se lanza en la misma llamada. Solo la violación de
``uq_app_user_email`` se traduce a ``EmailAlreadyRegistered``; cualquier otro fallo de la base se
propaga sin cambios. Cambiar un usuario que no existe es ``UserNotFound``, igual que en el doble en
memoria: se detecta comprobando que existe, no traduciendo errores de la base. Tras un fallo de la
base la transacción queda abortada: quien llama revierte.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.auth.adapters.postgres_tables import app_user, user_role
from app.modules.auth.domain.errors import EmailAlreadyRegistered, UserNotFound
from app.modules.auth.domain.roles import Role
from app.modules.auth.domain.user import User

# Clave única del candado de aviso de la administración de usuarios (bigint positivo).
ADMINISTRATION_LOCK_KEY = 0x41555448_00000001

_UNIQUE_EMAIL = "uq_app_user_email"


class PostgresUserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def lock_administration(self) -> None:
        """Candado de aviso de transacción: se libera solo al confirmar o revertir."""
        self._session.execute(select(func.pg_advisory_xact_lock(ADMINISTRATION_LOCK_KEY)))

    def get(self, user_id: UUID) -> User | None:
        return self._load(app_user.c.id == user_id)

    def find_by_email(self, email: str) -> User | None:
        return self._load(app_user.c.email == email)

    def count_active_admins(self) -> int:
        query = (
            select(func.count())
            .select_from(user_role.join(app_user, user_role.c.user_id == app_user.c.id))
            .where(user_role.c.role == Role.ADMIN.value, app_user.c.active.is_(True))
        )
        return self._session.execute(query).scalar_one()

    def add(self, user: User) -> None:
        email_taken = False
        try:
            self._session.execute(
                insert(app_user).values(
                    id=user.id,
                    email=user.email,
                    full_name=user.full_name,
                    active=user.active,
                    created_at=user.created_at,
                    deactivated_at=user.deactivated_at,
                )
            )
        except IntegrityError as error:
            if _violated_constraint(error) != _UNIQUE_EMAIL:
                raise
            email_taken = True
        if email_taken:
            # Fuera del manejador: el error de la base contiene el correo y no debe quedar en
            # la cadena de la excepción (ni como causa ni como contexto).
            raise EmailAlreadyRegistered()
        if user.roles:
            self._session.execute(
                insert(user_role),
                [
                    {"user_id": user.id, "role": role.value}
                    for role in sorted(user.roles, key=lambda role: role.value)
                ],
            )

    def mark_deactivated(self, user_id: UUID, at: datetime) -> None:
        result = self._session.execute(
            update(app_user)
            .where(app_user.c.id == user_id)
            .values(active=False, deactivated_at=at)
        )
        if result.rowcount == 0:
            raise UserNotFound()

    def add_role(self, user_id: UUID, role: Role) -> None:
        self._require_user(user_id)
        self._session.execute(insert(user_role).values(user_id=user_id, role=role.value))

    def remove_role(self, user_id: UUID, role: Role) -> None:
        self._require_user(user_id)
        self._session.execute(
            delete(user_role).where(user_role.c.user_id == user_id, user_role.c.role == role.value)
        )

    def _require_user(self, user_id: UUID) -> None:
        exists = self._session.execute(
            select(app_user.c.id).where(app_user.c.id == user_id)
        ).first()
        if exists is None:
            raise UserNotFound()

    def _load(self, condition) -> User | None:
        row = self._session.execute(select(app_user).where(condition)).one_or_none()
        if row is None:
            return None
        roles = self._session.execute(
            select(user_role.c.role).where(user_role.c.user_id == row.id)
        ).scalars()
        # ``active`` no se lee: el usuario lo deriva de ``deactivated_at`` y la base garantiza
        # (``ck_app_user_active_deactivated_at``) que coinciden.
        return User(
            id=row.id,
            email=row.email,
            full_name=row.full_name,
            roles=frozenset(Role(value) for value in roles),
            created_at=row.created_at,
            deactivated_at=row.deactivated_at,
        )


def _violated_constraint(error: IntegrityError) -> str | None:
    diagnostics = getattr(error.orig, "diag", None)
    return getattr(diagnostics, "constraint_name", None)
