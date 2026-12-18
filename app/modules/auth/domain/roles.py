"""Roles del sistema y su conversión estricta desde texto."""

from enum import StrEnum

from app.modules.auth.domain.errors import InvalidRole


class Role(StrEnum):
    ADMIN = "ADMIN"
    SUPERVISOR = "SUPERVISOR"
    FORMULA_ADMIN = "FORMULA_ADMIN"
    RELEASE_APPROVER = "RELEASE_APPROVER"
    VIEWER = "VIEWER"

    @classmethod
    def parse(cls, text: object) -> "Role":
        """Convierte el nombre exacto en mayúsculas; todo lo demás es InvalidRole.

        No recorta espacios ni cambia mayúsculas: `Admin` y ` ADMIN` se rechazan.
        """
        if isinstance(text, cls):
            return text
        if isinstance(text, str):
            try:
                return cls(text)
            except ValueError:
                pass
        raise InvalidRole()
