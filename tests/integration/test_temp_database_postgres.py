"""Pruebas contra PostgreSQL real. Crean y eliminan solo bases propias de la ejecución.

Bases que se crean: ``appweb_test_<fecha>_<hex>`` y, como bases ajenas ficticias,
``zz_ajena_<hex>``, ``appweb_test_ajena_<hex>`` y ``appweb_test_20000101000000_<hex>``. Ninguna prueba toca ``appweb_dev``.
"""

import threading
import time
from contextlib import contextmanager

import pytest
from sqlalchemy import text
from sqlalchemy.engine import make_url

from app.shared.database import DatabaseError, create_database_engine
from tests.support import temp_database
from tests.support.foreign_database import foreign_databases
from tests.support.temp_database import (
    NAME_PATTERN,
    CreatedDatabase,
    TemporaryDatabaseError,
    drop_temporary_database,
    read_role_attributes,
    temporary_database,
)

pytestmark = pytest.mark.database


@contextmanager
def maintenance(database_settings):
    """Conexión en autocommit a la base de mantenimiento con la credencial de pruebas."""
    engine = create_database_engine(database_settings.url, "TEST_DATABASE_URL")
    try:
        with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
            yield connection
    finally:
        engine.dispose()


def exists(database_settings, name):
    with maintenance(database_settings) as connection:
        query = text("SELECT count(*) FROM pg_database WHERE datname = :name")
        return connection.execute(query, {"name": name}).scalar_one() == 1


def current_database(url):
    engine = create_database_engine(url)
    try:
        with engine.connect() as connection:
            return connection.execute(text("SELECT current_database()")).scalar_one()
    finally:
        engine.dispose()


@pytest.fixture
def foreign_database(database_settings):
    """Bases ficticias ajenas a la utilidad; se eliminan al terminar la prueba."""
    with foreign_databases(database_settings) as create:
        yield create


def test_la_credencial_de_pruebas_tiene_solo_createdb(database_settings):
    with maintenance(database_settings) as connection:
        attributes = read_role_attributes(connection)

    assert attributes.createdb
    assert not (attributes.superuser or attributes.createrole)
    assert not (attributes.replication or attributes.bypassrls)
    assert attributes.memberships == ()


def test_consulta_en_la_base_configurada(temporary_db, database_settings):
    assert NAME_PATTERN.fullmatch(temporary_db.name)
    conectada = current_database(temporary_db.url)
    assert conectada == temporary_db.name

    with temporary_database(database_settings) as otra:
        assert otra.name != temporary_db.name
        conectada_otra = current_database(otra.url)
        assert conectada_otra == otra.name


def test_public_no_puede_conectarse_a_la_base_temporal(temporary_db, database_settings):
    with maintenance(database_settings) as connection:
        acl = connection.execute(
            text("SELECT datacl::text FROM pg_database WHERE datname = :name"),
            {"name": temporary_db.name},
        ).scalar_one()

    assert not any(item.startswith("=") for item in acl.strip("{}").split(","))


def test_contrasena_incorrecta(database_settings):
    with maintenance(database_settings):
        pass  # Con la clave correcta hay conexión: el fallo de abajo se debe a la clave.
    wrong = "clave-incorrecta-ficticia-T06-9z3q"
    url = make_url(database_settings.url).set(password=wrong).render_as_string(hide_password=False)
    engine = create_database_engine(url, "TEST_DATABASE_URL")

    with pytest.raises(DatabaseError, match="TEST_DATABASE_URL") as error:
        engine.connect()

    assert wrong not in str(error.value)
    engine.dispose()


def connections_to(database_settings, name, timeout=10.0):
    """Conexiones a ``name``; espera a que el servidor retire las que se acaban de cerrar."""
    limit = time.monotonic() + timeout
    query = text("SELECT count(*) FROM pg_stat_activity WHERE datname = :name")
    with maintenance(database_settings) as connection:
        while True:
            total = connection.execute(query, {"name": name}).scalar_one()
            if total == 0 or time.monotonic() > limit:
                return total
            time.sleep(0.1)


def test_antes_de_eliminar_no_quedan_conexiones(database_settings, monkeypatch):
    """Recorrido normal: el pool se libera antes de ``DROP DATABASE``."""
    al_eliminar = []
    eliminar = temp_database.drop_temporary_database

    def observar(admin, created):
        al_eliminar.append(connections_to(database_settings, created.name))
        eliminar(admin, created)

    monkeypatch.setattr(temp_database, "drop_temporary_database", observar)

    with temporary_database(database_settings) as database:
        with database.create_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        # La conexión volvió al pool y sigue abierta en el servidor.

    assert al_eliminar == [0]
    assert not exists(database_settings, database.name)


def test_force_elimina_aunque_quede_una_conexion_retenida(database_settings):
    """Red de seguridad: un motor no registrado con una conexión que nadie cerró."""
    with temporary_database(database_settings) as database:
        engine = create_database_engine(database.url)
        abierta = engine.connect()

    assert not exists(database_settings, database.name)
    abierta.invalidate()
    engine.dispose()


@pytest.mark.parametrize("momento", ["preparacion", "prueba"])
def test_un_fallo_elimina_solo_la_base_propia(database_settings, foreign_database, momento):
    ajena = foreign_database("appweb_test_ajena")
    creada = []

    def preparar(database):
        creada.append(database.name)
        if momento == "preparacion":
            raise RuntimeError("fallo provocado")

    with pytest.raises(RuntimeError, match="fallo provocado"):
        with temporary_database(database_settings, prepare=preparar):
            raise RuntimeError("fallo provocado")

    assert not exists(database_settings, creada[0])
    assert exists(database_settings, ajena)


@pytest.mark.parametrize("prefix", ["zz_ajena", "appweb_test_ajena", "appweb_test_20000101000000"])
def test_la_limpieza_rechaza_una_base_ajena(database_settings, foreign_database, prefix):
    ajena = foreign_database(prefix)
    engine = create_database_engine(database_settings.url, "TEST_DATABASE_URL")
    with maintenance(database_settings) as connection:
        oid = connection.execute(
            text("SELECT oid FROM pg_database WHERE datname = :name"), {"name": ajena}
        ).scalar_one()

    with pytest.raises(TemporaryDatabaseError, match="No se elimina"):
        drop_temporary_database(engine, CreatedDatabase(name=ajena, oid=oid))

    assert exists(database_settings, ajena)
    engine.dispose()


def test_dos_ejecuciones_simultaneas_no_comparten_base(database_settings):
    barrera = threading.Barrier(2, timeout=60)
    nombres, errores = [], []

    def ejecutar():
        try:
            with temporary_database(database_settings) as database:
                nombres.append(database.name)
                barrera.wait()  # Las dos bases existen a la vez.
                conectada = current_database(database.url)
                assert conectada == database.name
                barrera.wait()
        except Exception as error:
            errores.append(error)
            barrera.abort()

    hilos = [threading.Thread(target=ejecutar) for _ in range(2)]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join(timeout=120)

    assert errores == []
    assert len(set(nombres)) == 2
    assert not any(exists(database_settings, nombre) for nombre in nombres)
