"""Motor de base de datos: parámetros, creación diferida y errores sin credenciales."""

import traceback

import pytest
from sqlalchemy.orm import Session

from app.shared.database import Database, DatabaseError, create_database_engine

PASSWORD = "clave-bd-ficticia-T06-4k9d"
URL = f"postgresql+psycopg://usuario_ficticio:{PASSWORD}@host.invalid:5432/base_ficticia"


def test_motor_con_los_parametros_del_plan():
    engine = create_database_engine(URL)

    assert engine.echo is False
    assert engine.hide_parameters is True
    assert engine.pool._pre_ping is True
    assert engine.pool.timeout() == 10
    assert PASSWORD not in repr(engine)


@pytest.mark.parametrize("url", [None, "", "   "])
@pytest.mark.parametrize("variable", ["DATABASE_URL", "TEST_DATABASE_URL"])
def test_sin_url_el_error_nombra_la_variable(url, variable):
    with pytest.raises(DatabaseError, match=rf"\b{variable}\b"):
        create_database_engine(url, variable)


@pytest.mark.parametrize(
    "url",
    [
        f"no es una url {PASSWORD}",
        f"postgresql+psycopg://usuario:{PASSWORD}@host:puerto/base",
        f"sqlite:///{PASSWORD}",
        f"postgresql://usuario:{PASSWORD}@host.invalid/base",
        f"postgresql+psycopg://usuario:{PASSWORD}@host.invalid/base?connect_timeout=x&port=y",
    ],
)
def test_url_mal_formada_no_revela_la_cadena(url, caplog):
    caplog.set_level("DEBUG")

    try:
        engine = create_database_engine(url)
        with engine.connect():
            pass
    except DatabaseError as error:
        capturado = error
    else:
        pytest.fail("se esperaba DatabaseError")

    traza = "".join(traceback.format_exception(capturado))
    assert "DATABASE_URL" in str(capturado)
    assert PASSWORD not in str(capturado) + repr(capturado) + traza + caplog.text
    assert capturado.__cause__ is None
    assert capturado.__context__ is None


def test_database_crea_el_motor_al_primer_uso_y_lo_libera():
    database = Database(URL)
    assert database.is_initialized is False

    engine = database.engine

    assert database.is_initialized is True
    assert database.engine is engine
    with database.new_session() as session:
        assert isinstance(session, Session)
        assert session.get_bind() is engine
    database.dispose()
    assert database.is_initialized is False
    assert PASSWORD not in repr(database)


def test_database_sin_url_solo_falla_al_usarla():
    database = Database(None)
    database.dispose()

    with pytest.raises(DatabaseError, match=r"\bDATABASE_URL\b"):
        database.engine
