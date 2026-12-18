"""Bases temporales de pruebas: validar privilegios, crear y eliminar solo lo propio.

No existe ninguna eliminación por patrón. Solo se elimina una base creada por este proceso,
con el mismo ``oid`` y cuyo propietario sea el rol conectado.
"""

import re
import secrets
import warnings
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Connection, Engine, text
from sqlalchemy.engine import make_url

from app.shared.database import DatabaseError, create_database_engine
from tests.support.database_settings import VARIABLE, CapturedDatabaseSettings

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"

NAME_PATTERN = re.compile(r"appweb_test_\d{14}_[0-9a-f]{8}")

# Bases creadas por este proceso: nombre y oid.
_created: set[tuple[str, int]] = set()


class TemporaryDatabaseError(Exception):
    """El mensaje nombra la condición o la base, nunca credenciales."""


@dataclass(frozen=True)
class RoleAttributes:
    createdb: bool
    superuser: bool
    createrole: bool
    replication: bool
    bypassrls: bool
    memberships: tuple[str, ...]


@dataclass(frozen=True)
class CreatedDatabase:
    name: str
    oid: int


@dataclass(frozen=True)
class TemporaryDatabase:
    """Base propia. Sus motores se piden con ``create_engine`` para liberarlos antes de borrarla."""

    name: str
    url: str = field(repr=False)
    engine_factory: Callable[[str, str], Engine] = field(
        default=create_database_engine, repr=False, compare=False
    )
    engines: list[Engine] = field(default_factory=list, repr=False, compare=False)

    def create_engine(self) -> Engine:
        """Motor registrado. Quien lo usa cierra sus conexiones; aquí se libera el pool."""
        engine = self.engine_factory(self.url, VARIABLE)
        self.engines.append(engine)
        return engine

    def dispose_engines(self) -> None:
        """Libera todos los pools. Un fallo se avisa y no impide eliminar la base."""
        while self.engines:
            try:
                self.engines.pop().dispose()
            except Exception as error:
                warnings.warn(
                    f"No se pudo liberar un motor de {self.name} ({type(error).__name__}).",
                    stacklevel=2,
                )


def alembic_config(database: TemporaryDatabase, script_location: Path | None = None) -> Config:
    """Configuración de Alembic dirigida a ``database``; la URL no pasa por ningún archivo."""
    config = Config(str(ALEMBIC_INI))
    config.attributes["database_url"] = database.url
    config.attributes["database_variable"] = VARIABLE
    if script_location is not None:
        config.set_main_option("script_location", str(script_location).replace("%", "%%"))
    return config


def upgrade(database: TemporaryDatabase, script_location: Path | None = None) -> None:
    """Aplica las migraciones hasta la última revisión."""
    command.upgrade(alembic_config(database, script_location), "head")


def downgrade(database: TemporaryDatabase, target: str = "base") -> None:
    """Revierte hasta ``target`` (por defecto el inicio). Solo para bases temporales."""
    command.downgrade(alembic_config(database), target)


def generate_name() -> str:
    return f"appweb_test_{datetime.now(UTC):%Y%m%d%H%M%S}_{secrets.token_hex(4)}"


def read_role_attributes(connection: Connection) -> RoleAttributes:
    row = connection.execute(
        text(
            "SELECT rolcreatedb, rolsuper, rolcreaterole, rolreplication, rolbypassrls "
            "FROM pg_roles WHERE rolname = current_user"
        )
    ).one()
    memberships = connection.execute(
        text(
            "SELECT g.rolname FROM pg_auth_members m "
            "JOIN pg_roles r ON r.oid = m.member JOIN pg_roles g ON g.oid = m.roleid "
            "WHERE r.rolname = current_user ORDER BY g.rolname"
        )
    ).scalars()
    return RoleAttributes(*row, memberships=tuple(memberships))


def check_privileges(attributes: RoleAttributes) -> None:
    """Exige ``CREATEDB`` y ningún privilegio de administración ni membresía."""
    problems = [] if attributes.createdb else ["le falta CREATEDB"]
    for name in ("superuser", "createrole", "replication", "bypassrls"):
        if getattr(attributes, name):
            problems.append(f"tiene {name.upper()}")
    if attributes.memberships:
        problems.append("es miembro de: " + ", ".join(attributes.memberships))
    if problems:
        raise TemporaryDatabaseError(
            f"La credencial de {VARIABLE} no es válida para las pruebas: {'; '.join(problems)}."
        )


@contextmanager
def temporary_database(
    settings: CapturedDatabaseSettings,
    prepare: Callable[[TemporaryDatabase], None] | None = None,
    engine_factory: Callable[[str, str], Engine] = create_database_engine,
) -> Iterator[TemporaryDatabase]:
    """Crea una base propia, la entrega y la elimina siempre, también si algo falla.

    Antes de eliminarla libera los motores pedidos con ``TemporaryDatabase.create_engine``;
    ``FORCE`` queda como red de seguridad para lo que no se haya cerrado.

    ``prepare`` recibe la base recién creada; para entregarla migrada se pasa ``upgrade``.
    """
    if settings.forbidden_reason is not None:
        raise TemporaryDatabaseError(
            f"Prohibido crear o eliminar bases de pruebas: {settings.forbidden_reason}."
        )
    if settings.url is None:
        raise TemporaryDatabaseError(f"Falta la variable {VARIABLE}; no se usa ninguna otra.")

    admin = engine_factory(settings.url, VARIABLE)
    try:
        name = _create(admin)
        with _dropped_at_exit(admin, name):
            database = TemporaryDatabase(
                name=name,
                url=make_url(settings.url).set(database=name).render_as_string(hide_password=False),
                engine_factory=engine_factory,
            )
            try:
                if prepare is not None:
                    prepare(database)
                yield database
            finally:
                database.dispose_engines()
    finally:
        admin.dispose()


def _autocommit(admin: Engine):
    return admin.connect().execution_options(isolation_level="AUTOCOMMIT")


def _quoted(name: str) -> str:
    if not NAME_PATTERN.fullmatch(name):
        raise TemporaryDatabaseError(f"No se elimina ni se crea: nombre no permitido {name!r}.")
    return f'"{name}"'


def _create(admin: Engine) -> str:
    with _autocommit(admin) as connection:
        check_privileges(read_role_attributes(connection))
        name = generate_name()
        try:
            connection.execute(text(f"CREATE DATABASE {_quoted(name)} TEMPLATE template0"))
        except Exception as error:
            raise TemporaryDatabaseError(
                f"Falló la creación de {name} ({type(error).__name__}); compruebe si quedó."
            ) from None
    return name


@contextmanager
def _dropped_at_exit(admin: Engine, name: str) -> Iterator[None]:
    """Envuelve todo lo posterior a ``CREATE DATABASE`` y conserva el error original."""
    created = None
    original = None
    try:
        with _autocommit(admin) as connection:
            row = _find(connection, name)
            if row is None:
                raise TemporaryDatabaseError(f"No se encuentra la base recién creada {name}.")
            created = CreatedDatabase(name=name, oid=row[0])
            _created.add((created.name, created.oid))
            connection.execute(
                text(f"REVOKE CONNECT, TEMPORARY ON DATABASE {_quoted(name)} FROM PUBLIC")
            )
        yield
    except BaseException as error:
        original = error
        raise
    finally:
        try:
            if created is None:
                raise TemporaryDatabaseError(f"No se pudo identificar {name}: no se elimina.")
            drop_temporary_database(admin, created)
        except Exception as error:
            reason = str(error) if isinstance(error, (TemporaryDatabaseError, DatabaseError)) else (
                f"fallo al eliminar ({type(error).__name__})"
            )
            message = f"Quedó sin eliminar la base {name}: {reason}"
            if original is None:
                raise TemporaryDatabaseError(message) from None
            original.add_note(message)


def _find(connection: Connection, name: str):
    return connection.execute(
        text(
            "SELECT oid, pg_get_userbyid(datdba) = current_user "
            "FROM pg_database WHERE datname = :name"
        ),
        {"name": name},
    ).one_or_none()


def drop_temporary_database(admin: Engine, created: CreatedDatabase) -> None:
    """Elimina una base propia tras comprobar nombre, ``oid`` y propietario."""
    quoted = _quoted(created.name)
    if (created.name, created.oid) not in _created:
        raise TemporaryDatabaseError(
            f"No se elimina {created.name}: no la creó esta ejecución."
        )
    with _autocommit(admin) as connection:
        row = _find(connection, created.name)
        if row is None or row[0] != created.oid or not row[1]:
            raise TemporaryDatabaseError(
                f"No se elimina {created.name}: no coincide el oid o el propietario."
            )
        connection.execute(text(f"DROP DATABASE {quoted} WITH (FORCE)"))
    _created.discard((created.name, created.oid))
