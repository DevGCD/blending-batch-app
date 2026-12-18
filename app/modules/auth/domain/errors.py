"""Errores de dominio de usuarios y roles.

Cada error tiene un mensaje fijo: nunca incluye el correo, el nombre ni el
motivo, para que no se filtren a registros ni a respuestas. Las familias
permiten a quien llama (F0-10) agrupar sin conocer cada error.
"""


class AuthError(Exception):
    """Base de todos los errores del módulo."""

    message = "Error de usuarios y roles."

    def __init__(self) -> None:
        super().__init__(self.message)


class AuthorizationError(AuthError):
    """El autor no puede realizar la operación."""

    message = "No autorizado."


class InvalidInputError(AuthError):
    """Alguna entrada no cumple las reglas."""

    message = "Entrada inválida."


class NotFoundError(AuthError):
    """El elemento buscado no existe."""

    message = "No encontrado."


class DuplicateError(AuthError):
    """El elemento ya existe."""

    message = "Duplicado."


class StateConflictError(AuthError):
    """El estado actual no permite la operación."""

    message = "Conflicto de estado."


class NotAuthorized(AuthorizationError):
    message = "El autor no está autorizado para esta operación."


class InvalidEmail(InvalidInputError):
    message = "El correo no es válido."


class InvalidFullName(InvalidInputError):
    message = "El nombre no es válido."


class InvalidRole(InvalidInputError):
    message = "El rol no es válido."


class RolesRequired(InvalidInputError):
    message = "El usuario debe tener al menos un rol."


class RepeatedRole(InvalidInputError):
    message = "La lista de roles tiene un rol repetido."


class UserNotFound(NotFoundError):
    message = "El usuario no existe."


class EmailAlreadyRegistered(DuplicateError):
    message = "El correo ya está registrado."


class UserDeactivated(StateConflictError):
    message = "El usuario está desactivado."


class AlreadyDeactivated(StateConflictError):
    message = "El usuario ya estaba desactivado."


class RoleAlreadyAssigned(StateConflictError):
    message = "El usuario ya tiene ese rol."


class RoleNotAssigned(StateConflictError):
    message = "El usuario no tiene ese rol."


class LastRole(StateConflictError):
    message = "No se puede retirar el último rol del usuario."


class LastActiveAdmin(StateConflictError):
    message = "Debe quedar al menos un administrador activo."
