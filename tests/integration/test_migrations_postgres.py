"""Migraciones contra PostgreSQL real, solo sobre bases temporales propias.

``downgrade`` nunca se ejecuta sobre la base de desarrollo.
"""

import shutil

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DataError

from app.shared.database import create_database_engine
from tests.support.foreign_database import foreign_databases
from tests.support.temp_database import ALEMBIC_INI, downgrade, temporary_database, upgrade

pytestmark = pytest.mark.database


def query(database, sql, **parameters):
    engine = database.create_engine()
    with engine.connect() as connection:
        return list(connection.execute(text(sql), parameters).scalars())


def tables(database):
    return query(
        database,
        "SELECT schemaname || '.' || tablename FROM pg_tables "
        "WHERE schemaname NOT IN ('pg_catalog', 'information_schema') ORDER BY 1",
    )


def revisions(database):
    return query(database, "SELECT version_num FROM alembic_version")


def database_exists(database_settings, name):
    engine = create_database_engine(database_settings.url, "TEST_DATABASE_URL")
    try:
        with engine.connect() as connection:
            sql = text("SELECT count(*) FROM pg_database WHERE datname = :name")
            return connection.execute(sql, {"name": name}).scalar_one() == 1
    finally:
        engine.dispose()


@pytest.fixture
def broken_migrations(tmp_path):
    """Copia de las migraciones con una revisión extra (sobre 0002) que crea una tabla y falla."""
    location = tmp_path / "migrations"
    shutil.copytree(ALEMBIC_INI.parent / "migrations", location)
    (location / "versions" / "0003_falla.py").write_text(
        "from alembic import op\n"
        'revision = "0003_falla"\n'
        'down_revision = "0002_users_roles"\n'
        "def upgrade():\n"
        '    op.execute("CREATE TABLE prueba_fallida (id integer)")\n'
        '    op.execute("SELECT 1/0")\n',
        encoding="utf-8",
    )
    return location


AUTH = ["public.app_user", "public.user_role"]
CON_AUTH = ["public.alembic_version", *AUTH]  # orden de ``tables``: alfabético


def test_aplicar_revertir_a_0001_y_volver_a_aplicar(database_settings):
    with temporary_database(database_settings) as database:
        assert tables(database) == []

        upgrade(database)
        assert tables(database) == CON_AUTH
        assert revisions(database) == ["0002_users_roles"]

        downgrade(database, "0001_base")
        assert tables(database) == ["public.alembic_version"]
        assert revisions(database) == ["0001_base"]

        upgrade(database)
        assert tables(database) == CON_AUTH
        assert revisions(database) == ["0002_users_roles"]


def test_revertir_hasta_base_deja_solo_la_tabla_de_versiones_vacia(database_settings):
    with temporary_database(database_settings) as database:
        upgrade(database)
        downgrade(database)  # por defecto, "base"
        assert tables(database) == ["public.alembic_version"]
        assert revisions(database) == []

        upgrade(database)
        assert tables(database) == CON_AUTH


def test_la_base_temporal_se_entrega_migrada(temporary_db):
    assert revisions(temporary_db) == ["0002_users_roles"]
    assert tables(temporary_db) == CON_AUTH


def test_una_migracion_fallida_no_queda_como_aplicada(database_settings, broken_migrations):
    with temporary_database(database_settings) as database:
        with pytest.raises(DataError, match="division by zero"):
            upgrade(database, broken_migrations)

        # La migración 0002 se revirtió junto con la fallida: una sola transacción.
        assert tables(database) == []


def test_si_falla_la_migracion_se_elimina_solo_la_base_propia(
    database_settings, broken_migrations
):
    creada = []

    def migrar(database):
        creada.append(database.name)
        upgrade(database, broken_migrations)

    with foreign_databases(database_settings) as create:
        ajena = create("appweb_test_ajena")

        with pytest.raises(DataError, match="division by zero"):
            with temporary_database(database_settings, prepare=migrar):
                pytest.fail("no debe entrar")

        assert not database_exists(database_settings, creada[0])
        assert database_exists(database_settings, ajena)
