"""Reloj de la aplicación. Quien necesite la hora actual lo recibe, para poder fijarla."""

from datetime import UTC, datetime
from typing import Protocol

from app.shared.timezones import require_aware


class Clock(Protocol):
    def now(self) -> datetime:
        """Instante actual en UTC, con zona."""
        ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(UTC)


class FixedClock:
    """Reloj detenido en un instante, para las pruebas."""

    def __init__(self, instant: datetime):
        self._instant = require_aware(instant).astimezone(UTC)

    def now(self) -> datetime:
        return self._instant
