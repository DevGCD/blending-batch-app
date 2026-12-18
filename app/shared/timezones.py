"""Zonas horarias: exigencia de instantes con zona y conversión a la hora de la planta."""

from datetime import datetime
from zoneinfo import ZoneInfo

PLANT_TIMEZONE = ZoneInfo("America/Chicago")


class NaiveDatetimeError(ValueError):
    """Se recibió una fecha sin zona horaria, que no identifica un instante."""


def require_aware(value: datetime) -> datetime:
    """Devuelve ``value`` si es un ``datetime`` con zona; en otro caso lanza el error."""
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise NaiveDatetimeError("Se requiere una fecha y hora con zona horaria.")
    return value


def to_plant_time(instant: datetime) -> datetime:
    """El mismo instante expresado en America/Chicago, con su horario de verano."""
    return require_aware(instant).astimezone(PLANT_TIMEZONE)
