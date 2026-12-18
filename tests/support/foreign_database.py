"""Bases ajenas ficticias para comprobar que la limpieza de la utilidad no las toca.

Con las mismas protecciones: privilegios validados antes de crear, y ``oid`` y propietario
comprobados antes de eliminar. Solo se eliminan las creadas aquí, por su nombre exacto.
"""

import re
import secrets
from collections.abc import Callable, Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, text

from app.shared.database import create_database_engine
from tests.support import temp_database
from tests.support.database_settings import VARIABLE, CapturedDatabaseSettings
from tests.support.temp_database import TemporaryDatabaseError

PREFIXES = ("zz_ajena", "appweb_test_ajena", "appweb_test_20000101000000")
_SUFFIX = re.compile(r"[0-9a-f]{8}")


@contextmanager
def foreign_databases(
    settings: CapturedDatabaseSettings,
    engine_factory: Callable[[str, str], Engine] = create_database_engine,
) -> Iterator[Callable[[str], str]]:
    """Entrega una función que crea una base ficticia y devuelve su nombre."""
    if settings.forbidden_reason is not None or settings.url is None:
        raise TemporaryDatabaseError(
            f"No se crean bases ficticias: {settings.forbidden_reason or 'falta ' + VARIABLE}."
        )

    admin = engine_factory(settings.url, VARIABLE)
    # Nombre -> oid; ``None`` mientras no se haya podido identificar.
    created: dict[str, int | None] = {}

    def create(prefix: str) -> str:
        suffix = secrets.token_hex(4)
        if prefix not in PREFIXES or not _SUFFIX.fullmatch(suffix):
            raise TemporaryDatabaseError(f"Prefijo de base ficticia no permitido: {prefix!r}.")
        name = f"{prefix}_{suffix}"
        with _autocommit(admin) as connection:
            temp_database.check_privileges(temp_database.read_role_attributes(connection))
            connection.execute(text(f'CREATE DATABASE "{name}" TEMPLATE template0'))
            created[name] = None
            row = temp_database._find(connection, name)
            if row is None:
                raise TemporaryDatabaseError(f"No se encuentra la base recién creada {name}.")
            created[name] = row[0]
        return name

    original = None
    try:
        yield create
    except BaseException as error:
        original = error
        raise
    finally:
        try:
            left = [name for name, oid in created.items() if not _drop(admin, name, oid)]
        finally:
            admin.dispose()
        if left:
            message = f"Quedaron sin eliminar las bases ficticias: {', '.join(left)}"
            if original is None:
                raise TemporaryDatabaseError(message)
            original.add_note(message)


def _autocommit(admin: Engine):
    return admin.connect().execution_options(isolation_level="AUTOCOMMIT")


def _drop(admin: Engine, name: str, oid: int | None) -> bool:
    """Elimina si coinciden ``oid`` y propietario. Un fallo no detiene las demás."""
    if oid is None:
        return False
    try:
        with _autocommit(admin) as connection:
            row = temp_database._find(connection, name)
            if row is None or row[0] != oid or not row[1]:
                return False
            connection.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
    except Exception:
        return False
    return True
