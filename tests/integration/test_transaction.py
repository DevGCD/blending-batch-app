"""Ruta transaccional y cableado de la aplicación, sin PostgreSQL.

Una sesión simulada registra qué se le pide en cada recorrido. La persistencia real está en
``test_transaction_postgres.py``. Las rutas de aquí solo existen en las pruebas.
"""

import socket
import threading

import anyio
import pytest
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.middleware.asyncexitstack import AsyncExitStackMiddleware
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import InvalidRequestError

from app.shared.database import Database, DatabaseError
from app.shared.transaction import TransactionalRoute, get_session

PASSWORD = "clave-ficticia-T08-4k9d"


class FakeSession:
    def __init__(self, events, failing=()):
        self.events = events
        self.failing = failing

    def _record(self, name):
        self.events.append(name)
        if name in self.failing:
            raise RuntimeError(f"fallo provocado en {name}")

    def commit(self):
        self._record("commit")

    def rollback(self):
        self._record("rollback")

    def close(self):
        self._record("close")


class FakeDatabase:
    def __init__(self, failing=()):
        self.events = []
        self.sessions = []
        self.failing = failing

    def new_session(self):
        session = FakeSession(self.events, self.failing)
        self.sessions.append(session)
        return session


def build_app(database):
    app = FastAPI()
    app.state.database = database
    router = APIRouter(route_class=TransactionalRoute)

    @router.get("/estado/{code}")
    def devolver(code: int, session=Depends(get_session)):
        return JSONResponse({"code": code}, status_code=code)

    @router.get("/lanzar/{code}")
    def lanzar(code: int, session=Depends(get_session)):
        raise HTTPException(status_code=code)

    @router.get("/excepcion")
    def excepcion(session=Depends(get_session)):
        raise ValueError("fallo del manejador")

    @router.get("/validacion")
    def validacion(numero: int, session=Depends(get_session)):
        return {}

    @router.get("/serializacion", response_model=int)
    def serializacion(session=Depends(get_session)):
        return "no es un entero"

    @router.get("/sin-sesion")
    def sin_sesion():
        return {}

    def otra_dependencia(session=Depends(get_session)):
        return session

    @router.get("/misma")
    def misma(request: Request, session=Depends(get_session), otra=Depends(otra_dependencia)):
        return {"misma": session is otra and session is get_session(request)}

    app.include_router(router, prefix="/t")

    @app.get("/fuera")
    def fuera(session=Depends(get_session)):
        return {}

    return app


def call(path, failing=()):
    database = FakeDatabase(failing)
    response = TestClient(build_app(database), raise_server_exceptions=False).get(path)
    return response, database


@pytest.mark.parametrize("code", [200, 201, 303, 399])
def test_una_respuesta_menor_que_400_confirma(code):
    database = FakeDatabase()
    client = TestClient(build_app(database))

    response = client.get(f"/t/estado/{code}", follow_redirects=False)

    assert response.status_code == code
    assert database.events == ["commit", "close"]


@pytest.mark.parametrize("code", [400, 404, 422, 500, 503])
def test_una_respuesta_de_error_devuelta_revierte(code):
    response, database = call(f"/t/estado/{code}")

    assert response.status_code == code
    assert database.events == ["rollback", "close"]


@pytest.mark.parametrize(
    ("path", "code"),
    [
        ("/t/lanzar/404", 404),
        ("/t/lanzar/503", 503),
        ("/t/excepcion", 500),
        ("/t/validacion?numero=x", 422),
        ("/t/serializacion", 500),
    ],
)
def test_una_excepcion_revierte(path, code):
    response, database = call(path)

    assert response.status_code == code
    assert database.events == ["rollback", "close"]


def test_si_falla_el_commit_no_se_responde_con_exito():
    response, database = call("/t/estado/200", failing=("commit",))

    assert response.status_code == 500
    assert database.events == ["commit", "rollback", "close"]


def test_un_fallo_al_revertir_no_oculta_la_respuesta(caplog):
    response, database = call("/t/lanzar/409", failing=("rollback",))

    assert response.status_code == 409
    assert database.events == ["rollback", "close"]
    assert "RuntimeError" in caplog.text


def test_un_fallo_al_cerrar_no_convierte_en_error_lo_confirmado(caplog):
    response, database = call("/t/estado/200", failing=("close",))

    assert response.status_code == 200
    assert database.events == ["commit", "close"]
    assert "RuntimeError" in caplog.text


def test_se_confirma_antes_de_enviar_la_respuesta():
    database = FakeDatabase()
    app = build_app(database)

    async def observada(scope, receive, send):
        async def enviar(message):
            database.events.append(message["type"])
            await send(message)

        await app(scope, receive, enviar)

    TestClient(observada).get("/t/estado/200")

    assert database.events.index("commit") < database.events.index("http.response.start")


def test_sin_pedir_la_sesion_no_se_crea():
    response, database = call("/t/sin-sesion")

    assert response.status_code == 200
    assert database.sessions == []


def test_una_peticion_usa_una_sola_sesion():
    response, database = call("/t/misma")

    assert response.json() == {"misma": True}
    assert len(database.sessions) == 1


def test_dos_peticiones_no_comparten_sesion():
    database = FakeDatabase()
    client = TestClient(build_app(database))

    client.get("/t/estado/200")
    client.get("/t/estado/200")

    assert len(database.sessions) == 2
    assert database.sessions[0] is not database.sessions[1]


def test_dos_peticiones_simultaneas_no_comparten_sesion():
    database = FakeDatabase()
    app = build_app(database)
    barrera = threading.Barrier(2, timeout=30)
    router = APIRouter(route_class=TransactionalRoute)

    @router.get("/espera")
    def espera(session=Depends(get_session)):
        barrera.wait()  # Las dos peticiones están abiertas a la vez.
        return {"sesion": id(session)}

    app.include_router(router)
    respuestas = []
    with TestClient(app) as client:
        hilos = [
            threading.Thread(target=lambda: respuestas.append(client.get("/espera")))
            for _ in range(2)
        ]
        for hilo in hilos:
            hilo.start()
        for hilo in hilos:
            hilo.join(timeout=60)

    assert [respuesta.status_code for respuesta in respuestas] == [200, 200]
    assert respuestas[0].json() != respuestas[1].json()
    assert database.events.count("commit") == 2
    assert database.events.count("close") == 2


def test_get_session_fuera_de_una_ruta_transaccional_falla():
    database = FakeDatabase()

    with pytest.raises(RuntimeError, match="TransactionalRoute"):
        TestClient(build_app(database)).get("/fuera")

    assert database.sessions == []


def test_una_peticion_cancelada_revierte_y_cierra():
    database = FakeDatabase()
    app = FastAPI()
    app.state.database = database

    async def lenta(session=Depends(get_session)):
        await anyio.sleep(30)

    stack = AsyncExitStackMiddleware(TransactionalRoute("/lenta", lenta).app)

    async def cancelar():
        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(message):
            raise AssertionError("no debe enviarse ninguna respuesta")

        scope = {
            "type": "http",
            "method": "GET",
            "path": "/lenta",
            "query_string": b"",
            "headers": [],
            "app": app,
        }
        with anyio.move_on_after(0.5) as limite:
            await stack(scope, receive, send)
        return limite.cancelled_caught

    assert anyio.run(cancelar)
    assert database.events == ["rollback", "close"]


def test_una_sesion_cerrada_no_se_puede_reutilizar():
    database = Database(f"postgresql+psycopg://u:{PASSWORD}@127.0.0.1:1/base")
    session = database.new_session()
    session.close()

    with pytest.raises(InvalidRequestError):
        session.execute(text("SELECT 1"))

    database.dispose()


def build_query_app(database):
    app = FastAPI()
    app.state.database = database
    router = APIRouter(route_class=TransactionalRoute)

    @router.get("/consulta")
    def consulta(session=Depends(get_session)):
        session.execute(text("SELECT 1"))
        return {}

    app.include_router(router)
    return app


def test_sin_database_url_la_ruta_falla_nombrando_la_variable():
    client = TestClient(build_query_app(Database(None)))

    with pytest.raises(DatabaseError, match="DATABASE_URL"):
        client.get("/consulta")


def closed_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def test_con_el_servidor_inaccesible_responde_500_sin_revelar_la_clave(caplog):
    database = Database(f"postgresql+psycopg://u:{PASSWORD}@127.0.0.1:{closed_port()}/base")
    client = TestClient(build_query_app(database), raise_server_exceptions=False)

    response = client.get("/consulta")

    assert response.status_code == 500
    assert PASSWORD not in response.text
    assert PASSWORD not in caplog.text
    assert database.engine.pool.checkedout() == 0
    database.dispose()


@pytest.mark.parametrize("con_url", [False, True], ids=["sin-url", "servidor-inaccesible"])
def test_health_no_usa_la_base(monkeypatch, import_app_main, con_url):
    if con_url:
        monkeypatch.setenv(
            "DATABASE_URL", f"postgresql+psycopg://u:{PASSWORD}@127.0.0.1:{closed_port()}/base"
        )
    app = import_app_main().app

    with TestClient(app) as client:
        response = client.get("/health")
        initialized = app.state.database.is_initialized

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "application": "App_Web Blending"}
    assert not initialized


def test_al_apagar_la_aplicacion_se_libera_el_motor(monkeypatch, import_app_main):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:c@host.invalid/base")
    app = import_app_main().app
    liberados = []

    with TestClient(app):
        engine = app.state.database.engine  # Se crea sin conectarse.
        original = engine.dispose
        monkeypatch.setattr(engine, "dispose", lambda: (liberados.append(True), original()))

    assert liberados == [True]
    assert not app.state.database.is_initialized
