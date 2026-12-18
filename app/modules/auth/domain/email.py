"""Normalización y sintaxis del correo.

Función pura: no consulta la red ni comprueba que el buzón exista.
El orden importa: primero ASCII sobre lo escrito, luego normalizar y por
último validar. Normalizar antes dejaría pasar caracteres no ASCII que
`strip()` descarta (U+00A0) o que `lower()` convierte en ASCII (U+212A).
"""

import re

from app.modules.auth.domain.errors import InvalidEmail

_ASCII_WHITESPACE = " \t\n\r\x0b\x0c"

_MAX_EMAIL = 254
_MAX_LOCAL = 64

# Caracteres que RFC 5322 admite sin comillas; ya en minúsculas.
_ATOM = r"[a-z0-9!#$%&'*+/=?^_`{|}~-]+"
_LOCAL = re.compile(rf"{_ATOM}(?:\.{_ATOM})*")
# De 1 a 63 caracteres, sin guion al principio ni al final.
_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


def normalize_email(text: object) -> str:
    """Devuelve el correo normalizado o lanza InvalidEmail, sin repetir lo recibido."""
    if not isinstance(text, str) or not text.isascii():
        raise InvalidEmail()
    email = text.strip(_ASCII_WHITESPACE).lower()
    if not _is_valid(email):
        raise InvalidEmail()
    return email


def _is_valid(email: str) -> bool:
    if len(email) > _MAX_EMAIL or email.count("@") != 1:
        return False
    local, domain = email.split("@")
    if len(local) > _MAX_LOCAL or not _LOCAL.fullmatch(local):
        return False
    labels = domain.split(".")
    if len(labels) < 2 or not all(_LABEL.fullmatch(label) for label in labels):
        return False
    # Cuatro números separados por puntos es una dirección IP.
    return not (len(labels) == 4 and all(label.isdigit() for label in labels))
