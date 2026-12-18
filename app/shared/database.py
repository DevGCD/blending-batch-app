"""Acceso a PostgreSQL: motor, sesiones y errores que no revelan credenciales.

Las trazas de pytest y otras herramientas muestran los argumentos de la función que lanza el
error. Por eso, antes de lanzar, se descartan las variables que contienen la cadena de conexión.
"""

import threading

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

DRIVER = "postgresql+psycopg"
CONNECT_TIMEOUT_SECONDS = 5
POOL_TIMEOUT_SECONDS = 10


class DatabaseError(Exception):
    """Fallo de configuración o de conexión. El mensaje es fijo y solo nombra la variable."""


def create_database_engine(url: str | None, variable: str = "DATABASE_URL") -> Engine:
    """Crea el motor sin conectarse todavía.

    ``variable`` es el nombre de la variable de la que procede ``url``, para los mensajes. Los
    errores no encadenan la excepción original: su texto puede repetir la cadena recibida.
    """
    if url is None or not url.strip():
        raise DatabaseError(f"Falta la variable {variable} para usar la base de datos.")

    engine = None
    try:
        parsed = make_url(url)
        if parsed.drivername == DRIVER:
            engine = create_engine(
                parsed,
                echo=False,
                hide_parameters=True,
                pool_pre_ping=True,
                pool_timeout=POOL_TIMEOUT_SECONDS,
                connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
            )
    except Exception:
        engine = None
    url = parsed = None
    if engine is None:
        raise DatabaseError(
            f"La variable {variable} no es una URL válida de la forma "
            f"{DRIVER}://usuario:clave@host:puerto/base."
        )

    _hide_connection_errors(engine, variable)
    return engine


def _hide_connection_errors(engine: Engine, variable: str) -> None:
    @event.listens_for(engine, "do_connect")
    def connect(dialect, connection_record, cargs, cparams):
        connection = None
        try:
            connection = dialect.loaded_dbapi.connect(*cargs, **cparams)
        except Exception:
            connection = None
        if connection is None:
            cargs = cparams = None
            raise DatabaseError(
                f"No se pudo conectar a la base de datos de {variable}: servidor inaccesible, "
                "credenciales rechazadas o base inexistente."
            )
        return connection


class Database:
    """Motor de la aplicación: se crea al primer uso y se libera con ``dispose``."""

    def __init__(self, url: str | None, variable: str = "DATABASE_URL"):
        self._url = url
        self._variable = variable
        self._engine: Engine | None = None
        self._lock = threading.Lock()

    @property
    def is_initialized(self) -> bool:
        return self._engine is not None

    @property
    def engine(self) -> Engine:
        with self._lock:
            if self._engine is None:
                self._engine = create_database_engine(self._url, self._variable)
            return self._engine

    def new_session(self) -> Session:
        """Sesión nueva. Quien la pide la cierra; aquí no se confirma ni se revierte nada.

        Cerrada, no se puede reutilizar: una escritura posterior quedaría sin confirmar.
        """
        return Session(self.engine, close_resets_only=False)

    def dispose(self) -> None:
        with self._lock:
            if self._engine is not None:
                self._engine.dispose()
                self._engine = None
