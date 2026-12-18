"""Entorno de Alembic.

La conexión la pasa quien invoca (las pruebas, en ``config.attributes``) y, si no, se toma de
``DATABASE_URL`` con las reglas de la aplicación. Ningún archivo versionado contiene la URL.
"""

from logging.config import fileConfig

from alembic import context

from app.config import load_settings
from app.shared.database import DatabaseError, create_database_engine

config = context.config

# Los registros solo se configuran desde la línea de órdenes, para no alterar los de quien invoca.
if config.cmd_opts is not None and config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)


def _create_engine():
    # Sin argumentos ni variables con la URL: las trazas no deben poder mostrarla.
    if "database_url" in config.attributes:
        return create_database_engine(
            config.attributes["database_url"], config.attributes["database_variable"]
        )
    return create_database_engine(load_settings().database_url, "DATABASE_URL")


def run_migrations() -> None:
    if context.is_offline_mode():
        raise DatabaseError("No se admite el modo --sql: las migraciones se aplican con conexión.")
    engine = _create_engine()
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=None)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


run_migrations()
