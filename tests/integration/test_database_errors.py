"""Fallos de conexión sin servidor PostgreSQL: error acotado y sin credenciales."""

import socket
import time
import traceback

import pytest

from app.shared.database import DatabaseError, create_database_engine

PASSWORD = "clave-bd-ficticia-T06-3n7v"
LIMITE_SEGUNDOS = 15  # El tiempo límite de conexión es de 5 s.


def url(port):
    return f"postgresql+psycopg://usuario_ficticio:{PASSWORD}@127.0.0.1:{port}/base_ficticia"


@pytest.fixture
def puerto_cerrado():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@pytest.fixture
def puerto_mudo():
    """Acepta la conexión TCP y nunca responde, como un túnel sin destino."""
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen(5)
        yield server.getsockname()[1]


@pytest.mark.parametrize("fixture", ["puerto_cerrado", "puerto_mudo"])
def test_servidor_inaccesible(fixture, request, caplog):
    caplog.set_level("DEBUG")
    engine = create_database_engine(url(request.getfixturevalue(fixture)))
    inicio = time.monotonic()

    with pytest.raises(DatabaseError, match=r"\bDATABASE_URL\b") as error:
        engine.connect()

    assert time.monotonic() - inicio < LIMITE_SEGUNDOS
    traza = "".join(traceback.format_exception(error.value))
    assert PASSWORD not in str(error.value) + repr(error.value) + traza + caplog.text
    assert error.value.__context__ is None
    engine.dispose()
