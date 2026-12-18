"""Transacción por petición contra PostgreSQL (criterios 4, 5 y 17).

La tabla y las rutas solo existen en las pruebas, en una base temporal propia. La restricción
única diferida hace fallar el ``commit`` de verdad: PostgreSQL la comprueba al confirmar.
"""

import threading
import time

import pytest
from fastapi import APIRouter, Depends, FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from sqlalchemy import Column, Integer, MetaData, String, Table, UniqueConstraint, insert, text
from sqlalchemy.exc import IntegrityError

from app.shared.database import Database
from app.shared.transaction import TransactionalRoute, get_session

pytestmark = pytest.mark.database

metadata = MetaData()
notes = Table(
    "prueba_peticiones",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("nota", String, nullable=False),
    UniqueConstraint("nota", deferrable=True, initially="DEFERRED"),
)

FAILURES = ["devuelta-400", "devuelta-503", "lanzada-409", "excepcion", "commit"]


def build_router(barrier=None):
    router = APIRouter(route_class=TransactionalRoute)

    @router.post("/notas/{modo}")
    def escribir(modo: str, session=Depends(get_session)):
        session.execute(insert(notes).values(nota=modo))
        if modo == "devuelta-400":
            return JSONResponse({}, status_code=400)
        if modo == "devuelta-503":
            return JSONResponse({}, status_code=503)
        if modo == "lanzada-409":
            raise HTTPException(status_code=409)
        if modo == "excepcion":
            raise RuntimeError("fallo provocado")
        if modo == "commit":
            session.execute(insert(notes).values(nota=modo))  # Falla al confirmar.
        return {"modo": modo}

    @router.get("/conexion")
    def conexion(session=Depends(get_session)):
        pid = session.execute(text("SELECT pg_backend_pid()")).scalar_one()
        if barrier is not None:
            barrier.wait()
        return {"pid": pid}

    return router


@pytest.fixture
def observer(temporary_db):
    """Otra conexión, ajena a las peticiones; crea la tabla de prueba."""
    engine = temporary_db.create_engine()
    with engine.begin() as connection:
        metadata.create_all(connection)
    return engine


@pytest.fixture
def database(temporary_db):
    database = Database(temporary_db.url, "TEST_DATABASE_URL")
    yield database
    database.dispose()  # Antes de que se elimine la base temporal.


@pytest.fixture
def app(database, observer):
    app = FastAPI()
    app.state.database = database
    app.include_router(build_router())
    return app


def stored(observer):
    with observer.connect() as connection:
        return list(connection.execute(text("SELECT nota FROM prueba_peticiones")).scalars())


def open_transactions(observer):
    with observer.connect() as connection:
        return connection.execute(
            text(
                "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() "
                "AND pid <> pg_backend_pid() AND state LIKE 'idle in transaction%'"
            )
        ).scalar_one()


def assert_released(database, observer):
    assert database.engine.pool.checkedout() == 0
    assert open_transactions(observer) == 0


def visible_when_the_response_starts(app, observer):
    """Envuelve la aplicación y anota qué ve otra conexión justo al empezar a responder."""
    seen = []

    async def observada(scope, receive, send):
        async def enviar(message):
            if message["type"] == "http.response.start":
                seen.append((message["status"], stored(observer)))
            await send(message)

        await app(scope, receive, enviar)

    return observada, seen


def test_con_exito_el_cambio_es_visible_antes_de_responder(app, database, observer):
    observada, seen = visible_when_the_response_starts(app, observer)

    response = TestClient(observada).post("/notas/exito")

    assert response.status_code == 200
    assert seen == [(200, ["exito"])]
    assert stored(observer) == ["exito"]
    assert_released(database, observer)


@pytest.mark.parametrize(
    ("modo", "code"), list(zip(FAILURES, [400, 503, 409, 500, 500], strict=True))
)
def test_un_error_no_deja_cambios_ni_conexiones(app, database, observer, modo, code):
    observada, seen = visible_when_the_response_starts(app, observer)

    response = TestClient(observada, raise_server_exceptions=False).post(f"/notas/{modo}")

    assert response.status_code == code
    assert seen == [(code, [])]
    assert stored(observer) == []
    assert_released(database, observer)


def test_el_fallo_provocado_ocurre_en_el_commit(app, database, observer):
    with pytest.raises(IntegrityError):
        TestClient(app).post("/notas/commit")

    assert stored(observer) == []
    assert_released(database, observer)


def test_los_errores_repetidos_no_agotan_el_pool(app, database, observer):
    client = TestClient(app, raise_server_exceptions=False)

    for _ in range(4):  # 20 peticiones: más que las 15 conexiones que admite el pool.
        for modo in FAILURES:
            client.post(f"/notas/{modo}")
    response = client.post("/notas/exito")

    assert response.status_code == 200
    assert stored(observer) == ["exito"]
    assert_released(database, observer)


def test_dos_peticiones_simultaneas_usan_conexiones_distintas(database, observer):
    app = FastAPI()
    app.state.database = database
    app.include_router(build_router(barrier=threading.Barrier(2, timeout=60)))
    respuestas = []

    with TestClient(app) as client:
        hilos = [
            threading.Thread(target=lambda: respuestas.append(client.get("/conexion")))
            for _ in range(2)
        ]
        for hilo in hilos:
            hilo.start()
        for hilo in hilos:
            hilo.join(timeout=120)

    assert [respuesta.status_code for respuesta in respuestas] == [200, 200]
    assert respuestas[0].json()["pid"] != respuestas[1].json()["pid"]
    assert_released(database, observer)


def other_connections(connection, expected, timeout=10.0):
    """Conexiones ajenas a ``connection``; espera a que el servidor refleje el cambio."""
    query = text(
        "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() "
        "AND pid <> pg_backend_pid()"
    )
    limit = time.monotonic() + timeout
    while True:
        connection.rollback()  # pg_stat_activity se congela dentro de una transacción.
        total = connection.execute(query).scalar_one()
        if total == expected or time.monotonic() > limit:
            return total
        time.sleep(0.1)


def test_al_apagar_la_aplicacion_no_quedan_conexiones(
    monkeypatch, import_app_main, temporary_db, observer
):
    """La aplicación real, con su lifespan y su ``/health``, más las rutas de prueba."""
    monkeypatch.setenv("DATABASE_URL", temporary_db.url)
    app = import_app_main().app
    app.include_router(build_router())

    with observer.connect() as connection:
        with TestClient(app) as client:
            assert client.get("/health").status_code == 200
            assert not app.state.database.is_initialized
            assert client.post("/notas/exito").status_code == 200
            en_servicio = other_connections(connection, 1)

        al_apagar = other_connections(connection, 0)

    assert en_servicio == 1  # La conexión libre del pool es válida mientras sirve.
    assert al_apagar == 0
    assert not app.state.database.is_initialized
