"""Tipo de columna de instante, sin base de datos.

Se ejercitan los procesadores que SQLAlchemy usaría con PostgreSQL y psycopg. La persistencia real
no se comprueba aquí.
"""

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import Column, MetaData, Table
from sqlalchemy.dialects.postgresql.psycopg import dialect as psycopg_dialect
from sqlalchemy.schema import CreateTable

from app.shared.timezones import NaiveDatetimeError
from app.shared.types import UTCDateTime

DIALECTO = psycopg_dialect()
CHICAGO = ZoneInfo("America/Chicago")
# Segunda 01:30 del 2026-11-01 en Chicago (fold=1): es el instante 07:30 UTC.
HORA_REPETIDA = datetime(2026, 11, 1, 1, 30, fold=1, tzinfo=CHICAGO)
INSTANTE = datetime(2026, 11, 1, 7, 30, tzinfo=UTC)


def al_guardar(valor):
    procesar = UTCDateTime().bind_processor(DIALECTO)
    return procesar(valor)


def al_leer(valor):
    procesar = UTCDateTime().result_processor(DIALECTO, None)
    return procesar(valor)


def test_la_columna_es_timestamptz_en_postgresql():
    tabla = Table("solo_prueba", MetaData(), Column("instante", UTCDateTime()))

    ddl = str(CreateTable(tabla).compile(dialect=DIALECTO))

    assert "instante TIMESTAMP WITH TIME ZONE" in ddl


@pytest.mark.parametrize("procesar", [al_guardar, al_leer], ids=["guardar", "leer"])
@pytest.mark.parametrize(
    "valor",
    [
        INSTANTE,
        HORA_REPETIDA,
        INSTANTE.astimezone(ZoneInfo("Asia/Kolkata")),
    ],
    ids=["utc", "chicago", "kolkata"],
)
def test_normaliza_a_utc_sin_cambiar_el_instante(procesar, valor):
    resultado = procesar(valor)

    assert resultado.tzinfo is UTC
    assert resultado.utcoffset() == timedelta(0)
    assert resultado.replace(tzinfo=None) == datetime(2026, 11, 1, 7, 30)


@pytest.mark.parametrize("procesar", [al_guardar, al_leer], ids=["guardar", "leer"])
def test_el_valor_nulo_se_conserva(procesar):
    assert procesar(None) is None


@pytest.mark.parametrize("procesar", [al_guardar, al_leer], ids=["guardar", "leer"])
def test_rechaza_una_fecha_sin_zona(procesar):
    with pytest.raises(NaiveDatetimeError):
        procesar(datetime(2026, 11, 1, 7, 30))
