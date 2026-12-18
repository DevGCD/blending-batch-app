"""Tipos de columna compartidos."""

from datetime import UTC, datetime

from sqlalchemy import DateTime
from sqlalchemy.types import TypeDecorator

from app.shared.timezones import require_aware


class UTCDateTime(TypeDecorator):
    """Columna ``timestamptz`` obligatoria para toda marca de tiempo.

    Rechaza fechas sin zona y entrega siempre el instante en UTC, sea cual sea la zona con la que
    llegue desde la sesión de base de datos. Al ejecutar una consulta, SQLAlchemy envuelve el
    rechazo en su ``StatementError``.
    """

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect) -> datetime | None:
        return _to_utc(value)

    def process_result_value(self, value: datetime | None, dialect) -> datetime | None:
        return _to_utc(value)


def _to_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    return require_aware(value).astimezone(UTC)
