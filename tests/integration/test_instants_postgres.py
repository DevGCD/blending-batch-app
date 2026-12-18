"""Persistencia de instantes (criterio 10) con una tabla que solo existe en las pruebas."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import Column, Integer, MetaData, Table, func, insert, select, text
from sqlalchemy.exc import StatementError

from app.shared.clock import FixedClock
from app.shared.timezones import to_plant_time
from app.shared.types import UTCDateTime

pytestmark = pytest.mark.database

# Desfase no entero, imposible de confundir con UTC o con la zona de la planta.
SESSION_ZONE = "Asia/Kolkata"
SESSION_OFFSET = timedelta(hours=5, minutes=30)

metadata = MetaData()
instants = Table(
    "prueba_instantes",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("instante", UTCDateTime, nullable=False),
)


@pytest.fixture
def connection(temporary_db):
    """Conexión con la zona de sesión distinta de UTC y la tabla de prueba creada."""
    engine = temporary_db.create_engine()
    with engine.connect() as connection:
        connection.execute(text(f"SET TIME ZONE '{SESSION_ZONE}'"))
        metadata.create_all(connection)
        connection.commit()
        yield connection


def test_la_columna_es_timestamptz(connection):
    tipo = connection.execute(
        text(
            "SELECT data_type FROM information_schema.columns "
            "WHERE table_name = 'prueba_instantes' AND column_name = 'instante'"
        )
    ).scalar_one()

    assert tipo == "timestamp with time zone"


@pytest.mark.parametrize(
    "instante",
    [
        datetime(2026, 11, 1, 6, 30, tzinfo=UTC),
        datetime(2026, 11, 1, 7, 30, tzinfo=UTC),
        datetime(2027, 3, 14, 7, 59, tzinfo=UTC),
        datetime(2027, 3, 14, 8, 0, tzinfo=UTC),
    ],
)
def test_se_recupera_el_mismo_instante(connection, instante):
    connection.execute(insert(instants).values(instante=FixedClock(instante).now()))
    connection.commit()

    sin_tipo = connection.execute(text("SELECT instante FROM prueba_instantes")).scalar_one()
    leido = connection.execute(select(instants.c.instante)).scalar_one()

    assert sin_tipo.utcoffset() == SESSION_OFFSET  # La zona de la sesión está en efecto.
    assert sin_tipo == instante
    assert leido == instante
    assert leido.utcoffset() == timedelta(0)


def test_un_instante_en_otra_zona_se_conserva(connection):
    instante = datetime(2026, 11, 1, 7, 30, tzinfo=UTC)
    connection.execute(insert(instants).values(instante=to_plant_time(instante)))
    connection.commit()

    assert connection.execute(select(instants.c.instante)).scalar_one() == instante


def test_una_fecha_sin_zona_se_rechaza(connection):
    with pytest.raises(StatementError, match="zona"):
        connection.execute(insert(instants).values(instante=datetime(2026, 11, 1, 6, 30)))
    connection.rollback()

    assert connection.execute(select(func.count()).select_from(instants)).scalar_one() == 0
