"""Conversión a la hora de la planta (America/Chicago).

Los instantes son los cuatro de la especificación de F0-03 (criterios 10 y 11).

Nota: al comparar fechas de zonas distintas, Python nunca considera igual una hora local ambigua,
y dentro de una misma zona compara solo la hora de pared. Por eso los instantes se comparan en UTC.
"""

from datetime import UTC, date, datetime, timedelta

import pytest

from app.shared.timezones import NaiveDatetimeError, to_plant_time

# (instante UTC, hora local en America/Chicago, desfase en horas)
CASOS = [
    (datetime(2026, 11, 1, 6, 30, tzinfo=UTC), datetime(2026, 11, 1, 1, 30), -5),
    (datetime(2026, 11, 1, 7, 30, tzinfo=UTC), datetime(2026, 11, 1, 1, 30), -6),
    (datetime(2027, 3, 14, 7, 59, tzinfo=UTC), datetime(2027, 3, 14, 1, 59), -6),
    (datetime(2027, 3, 14, 8, 0, tzinfo=UTC), datetime(2027, 3, 14, 3, 0), -5),
]


@pytest.mark.parametrize(("instante", "hora_local", "desfase"), CASOS)
def test_convierte_los_instantes_de_la_especificacion(instante, hora_local, desfase):
    resultado = to_plant_time(instante)

    assert resultado.replace(tzinfo=None) == hora_local
    assert resultado.utcoffset() == timedelta(hours=desfase)
    assert resultado.tzinfo.key == "America/Chicago"


@pytest.mark.parametrize(("instante", "hora_local", "desfase"), CASOS)
def test_la_conversion_conserva_el_instante(instante, hora_local, desfase):
    resultado = to_plant_time(instante)

    assert resultado.astimezone(UTC) == instante
    assert resultado.timestamp() == instante.timestamp()


def test_la_hora_repetida_corresponde_a_dos_instantes_distintos():
    primera = to_plant_time(CASOS[0][0])
    segunda = to_plant_time(CASOS[1][0])

    assert primera.replace(tzinfo=None) == segunda.replace(tzinfo=None)
    assert segunda.timestamp() - primera.timestamp() == 3600


def test_acepta_un_instante_que_no_viene_en_utc():
    instante = CASOS[3][0]

    resultado = to_plant_time(to_plant_time(instante))

    assert resultado.astimezone(UTC) == instante


@pytest.mark.parametrize("valor", [datetime(2026, 11, 1, 1, 30), date(2026, 11, 1)])
def test_rechaza_un_valor_sin_zona(valor):
    with pytest.raises(NaiveDatetimeError):
        to_plant_time(valor)
