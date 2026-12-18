"""Reloj del sistema y reloj fijo."""

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from app.shared.clock import FixedClock, SystemClock
from app.shared.timezones import NaiveDatetimeError

INSTANTE = datetime(2026, 11, 1, 6, 30, tzinfo=UTC)


def test_el_reloj_del_sistema_entrega_la_hora_actual_en_utc():
    antes = datetime.now(UTC)
    ahora = SystemClock().now()
    despues = datetime.now(UTC)

    assert ahora.tzinfo is UTC
    # Se acota entre dos lecturas, sin exigir una hora exacta.
    assert antes <= ahora <= despues


def test_el_reloj_fijo_devuelve_siempre_el_mismo_instante():
    reloj = FixedClock(INSTANTE)

    assert reloj.now() == INSTANTE
    assert reloj.now() == INSTANTE
    assert reloj.now().tzinfo is UTC


def test_el_reloj_fijo_normaliza_a_utc_sin_cambiar_el_instante():
    en_planta = datetime(2027, 3, 14, 3, 0, tzinfo=ZoneInfo("America/Chicago"))

    ahora = FixedClock(en_planta).now()

    assert ahora.tzinfo is UTC
    assert ahora == datetime(2027, 3, 14, 8, 0, tzinfo=UTC)
    assert ahora.timestamp() == en_planta.timestamp()


def test_el_reloj_fijo_admite_cualquier_desfase_de_origen():
    origen = INSTANTE.astimezone(ZoneInfo("Asia/Kolkata"))

    assert origen.utcoffset() == timedelta(hours=5, minutes=30)
    assert FixedClock(origen).now() == INSTANTE


def test_el_reloj_fijo_rechaza_una_fecha_sin_zona():
    with pytest.raises(NaiveDatetimeError):
        FixedClock(datetime(2026, 11, 1, 6, 30))
