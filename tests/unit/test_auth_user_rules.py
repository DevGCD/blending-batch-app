"""Reglas del dominio de usuarios y roles: roles, errores, nombre y usuario."""

import traceback
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from app.modules.auth.domain import errors
from app.modules.auth.domain.roles import Role
from app.modules.auth.domain.user import User, normalize_full_name

CINCO_ROLES = {"ADMIN", "SUPERVISOR", "FORMULA_ADMIN", "RELEASE_APPROVER", "VIEWER"}


def test_hay_exactamente_los_cinco_roles():
    assert {r.value for r in Role} == CINCO_ROLES
    assert len(Role) == 5


@pytest.mark.parametrize("nombre", sorted(CINCO_ROLES))
def test_se_aceptan_los_nombres_exactos_en_mayusculas(nombre):
    assert Role.parse(nombre).value == nombre


@pytest.mark.parametrize(
    "texto",
    [
        "SUPERUSER",
        "admin",
        "Admin",
        "",
        " ",
        " ADMIN",
        "ADMIN ",
        " ADMIN ",
        "ADMIN\n",
        "FORMULA ADMIN",
        None,
        1,
    ],
)
def test_se_rechaza_con_invalid_role_todo_lo_que_no_es_un_nombre_exacto(texto):
    with pytest.raises(errors.InvalidRole):
        Role.parse(texto)


FAMILIAS = {
    errors.AuthorizationError: [errors.NotAuthorized],
    errors.InvalidInputError: [
        errors.InvalidEmail,
        errors.InvalidFullName,
        errors.InvalidRole,
        errors.RolesRequired,
        errors.RepeatedRole,
    ],
    errors.NotFoundError: [errors.UserNotFound],
    errors.DuplicateError: [errors.EmailAlreadyRegistered],
    errors.StateConflictError: [
        errors.UserDeactivated,
        errors.AlreadyDeactivated,
        errors.RoleAlreadyAssigned,
        errors.RoleNotAssigned,
        errors.LastRole,
        errors.LastActiveAdmin,
    ],
}
TODOS = [(f, e) for f, es in FAMILIAS.items() for e in es]


@pytest.mark.parametrize(("familia", "error"), TODOS)
def test_cada_error_es_de_su_familia_y_del_modulo(familia, error):
    assert issubclass(error, familia)
    assert issubclass(error, errors.AuthError)


def test_las_familias_son_distintas_entre_si():
    familias = list(FAMILIAS)
    for a in familias:
        for b in familias:
            if a is not b:
                assert not issubclass(a, b)


@pytest.mark.parametrize(("familia", "error"), TODOS)
def test_el_mensaje_es_fijo_y_no_lleva_datos(familia, error):
    mensaje = str(error())
    assert mensaje == error.message
    assert mensaje
    assert error().args == (error.message,)


def test_un_error_no_acepta_datos_que_se_filtren_al_mensaje():
    with pytest.raises(TypeError):
        errors.InvalidEmail("ana@empresa.com")  # type: ignore[call-arg]


def test_el_rechazo_de_un_rol_no_repite_el_texto_recibido():
    with pytest.raises(errors.InvalidRole) as exc:
        Role.parse("SECRETO")
    error = exc.value
    assert "SECRETO" not in str(error)
    assert "SECRETO" not in repr(error)
    assert "SECRETO" not in repr(error.args)
    assert error.__cause__ is None
    assert error.__context__ is None
    # La traza completa cita la línea de esta prueba; la del propio error, no.
    assert "SECRETO" not in "".join(traceback.format_exception_only(error))
    marcos = traceback.extract_tb(error.__traceback__)
    assert all("SECRETO" not in (m.line or "") for m in marcos if "domain" in m.filename)


@pytest.mark.parametrize(("familia", "error"), TODOS)
def test_repr_y_args_de_cada_error_no_llevan_datos(familia, error):
    instancia = error()
    assert repr(instancia) == f"{error.__name__}({error.message!r})"
    assert instancia.args == (error.message,)
    assert instancia.__cause__ is None
    assert instancia.__context__ is None


# Nombre completo (criterios 6 y 29).

NBSP = "\u00a0"


@pytest.mark.parametrize("nombre", ["", "   ", "\t\n", NBSP, f" {NBSP} \u2003 ", None, 1])
def test_nombre_vacio_o_solo_espacios_se_rechaza(nombre):
    with pytest.raises(errors.InvalidFullName):
        normalize_full_name(nombre)


@pytest.mark.parametrize(
    ("escrito", "guardado"),
    [
        ("A", "A"),
        ("José Ñandú López", "José Ñandú López"),
        ("  José Ñandú López  ", "José Ñandú López"),
        (f"{NBSP}José Ñandú López\n", "José Ñandú López"),
        ("ñ" * 200, "ñ" * 200),
        (f"  {'ñ' * 200}  ", "ñ" * 200),
    ],
)
def test_nombre_valido_se_guarda_sin_espacios_exteriores(escrito, guardado):
    assert normalize_full_name(escrito) == guardado


@pytest.mark.parametrize("nombre", ["ñ" * 201, f"  {'ñ' * 201}  ", "a" * 201])
def test_nombre_de_201_puntos_de_codigo_se_rechaza(nombre):
    with pytest.raises(errors.InvalidFullName):
        normalize_full_name(nombre)


def test_la_longitud_se_cuenta_en_puntos_de_codigo_no_en_bytes():
    nombre = "ñ" * 200
    assert len(nombre.encode("utf-8")) == 400
    assert normalize_full_name(nombre) == nombre


# Alta.

IDENTIFICADOR = UUID("00000000-0000-0000-0000-000000000001")
CREADO = datetime(2026, 12, 10, 15, 0, tzinfo=UTC)
DESPUES = CREADO + timedelta(days=1)


def alta(**cambios):
    datos = {
        "user_id": IDENTIFICADOR,
        "email": "ana@empresa.com",
        "full_name": "Ana López",
        "roles": ["SUPERVISOR"],
        "now": CREADO,
    }
    return User.register(**(datos | cambios))


def test_el_alta_crea_un_usuario_activo_con_los_datos_normalizados():
    usuario = alta(
        email="  Ana@Empresa.com ", full_name="  Ana López ", roles=["SUPERVISOR", "ADMIN"]
    )
    assert usuario.id == IDENTIFICADOR
    assert usuario.email == "ana@empresa.com"
    assert usuario.full_name == "Ana López"
    assert usuario.roles == {Role.SUPERVISOR, Role.ADMIN}
    assert usuario.created_at == CREADO
    assert usuario.active
    assert usuario.deactivated_at is None


@pytest.mark.parametrize(
    ("cambios", "error"),
    [
        ({"email": "ana@localhost"}, errors.InvalidEmail),
        ({"full_name": "   "}, errors.InvalidFullName),
        ({"full_name": "ñ" * 201}, errors.InvalidFullName),
        ({"roles": []}, errors.RolesRequired),
        ({"roles": ["ADMIN", "ADMIN"]}, errors.RepeatedRole),
        ({"roles": ["ADMIN", "VIEWER", Role.ADMIN]}, errors.RepeatedRole),
        ({"roles": ["SUPERUSER"]}, errors.InvalidRole),
        ({"roles": ["admin"]}, errors.InvalidRole),
        ({"roles": [""]}, errors.InvalidRole),
        ({"roles": ["ADMIN", "SUPERUSER"]}, errors.InvalidRole),
        ({"roles": "ADMIN"}, errors.InvalidRole),
        ({"roles": ""}, errors.InvalidRole),
    ],
)
def test_el_alta_rechaza_datos_invalidos(cambios, error):
    with pytest.raises(error):
        alta(**cambios)


@pytest.mark.parametrize(
    ("cambios", "error"),
    [
        ({"email": "x", "full_name": "", "roles": []}, errors.InvalidEmail),
        ({"full_name": "", "roles": []}, errors.InvalidFullName),
        ({"roles": ["SUPERUSER", "SUPERUSER"]}, errors.InvalidRole),
    ],
)
def test_con_varias_entradas_invalidas_manda_el_orden_correo_nombre_roles(cambios, error):
    with pytest.raises(error):
        alta(**cambios)


# Administrador.


@pytest.mark.parametrize("rol", list(Role))
def test_solo_el_rol_admin_hace_administrador(rol):
    assert alta(roles=[rol]).is_administrator is (rol is Role.ADMIN)


def test_admin_con_otros_roles_es_administrador_y_desactivado_deja_de_serlo():
    usuario = alta(roles=["VIEWER", "ADMIN"])
    assert usuario.is_administrator
    assert not usuario.deactivated(DESPUES).is_administrator


# Inmutabilidad.


@pytest.mark.parametrize(
    "campo", ["id", "email", "full_name", "roles", "created_at", "deactivated_at"]
)
def test_no_se_puede_reasignar_ningun_campo(campo):
    usuario = alta()
    with pytest.raises(FrozenInstanceError):
        setattr(usuario, campo, None)


def test_cambiar_la_lista_usada_en_el_alta_no_cambia_al_usuario():
    roles = ["SUPERVISOR"]
    usuario = alta(roles=roles)
    roles.append("ADMIN")
    assert usuario.roles == {Role.SUPERVISOR}


def test_cambiar_el_conjunto_recibido_por_el_constructor_no_cambia_al_usuario():
    roles = {Role.SUPERVISOR}
    usuario = User(IDENTIFICADOR, "ana@empresa.com", "Ana", roles, CREADO)
    roles.add(Role.ADMIN)
    assert usuario.roles == {Role.SUPERVISOR}


def test_los_roles_expuestos_no_se_pueden_alterar():
    usuario = alta()
    assert isinstance(usuario.roles, frozenset)
    assert not hasattr(usuario.roles, "add")


# Transiciones (criterios 14, 15 y 17).


def foto(usuario):
    return (
        usuario.id,
        usuario.email,
        usuario.full_name,
        usuario.roles,
        usuario.created_at,
        usuario.deactivated_at,
    )


def test_desactivar_devuelve_un_usuario_nuevo_y_conserva_el_original():
    original = alta(roles=["SUPERVISOR", "ADMIN"])
    antes = foto(original)
    nuevo = original.deactivated(DESPUES)
    assert not nuevo.active
    assert nuevo.deactivated_at == DESPUES
    assert foto(nuevo)[:5] == antes[:5]
    assert foto(original) == antes
    assert original.active


@pytest.mark.parametrize("rol", [Role.ADMIN, "ADMIN"])
def test_asignar_anade_el_rol_y_conserva_el_original(rol):
    original = alta()
    antes = foto(original)
    nuevo = original.with_role(rol)
    assert nuevo.roles == {Role.SUPERVISOR, Role.ADMIN}
    assert foto(original) == antes


@pytest.mark.parametrize("rol", [Role.ADMIN, "ADMIN"])
def test_retirar_quita_solo_ese_rol_y_conserva_el_original(rol):
    original = alta(roles=["SUPERVISOR", "ADMIN"])
    antes = foto(original)
    nuevo = original.without_role(rol)
    assert nuevo.roles == {Role.SUPERVISOR}
    assert nuevo.active
    assert foto(original) == antes


@pytest.mark.parametrize(
    ("operacion", "error"),
    [
        (lambda u: u.with_role("SUPERVISOR"), errors.RoleAlreadyAssigned),
        (lambda u: u.without_role("VIEWER"), errors.RoleNotAssigned),
        (lambda u: u.without_role("SUPERVISOR"), errors.LastRole),
        (lambda u: u.with_role("SUPERUSER"), errors.InvalidRole),
        (lambda u: u.without_role("admin"), errors.InvalidRole),
    ],
    ids=["asignado", "no-asignado", "ultimo-rol", "asignar-invalido", "retirar-invalido"],
)
def test_una_operacion_rechazada_no_cambia_al_usuario(operacion, error):
    usuario = alta()
    antes = foto(usuario)
    with pytest.raises(error):
        operacion(usuario)
    assert foto(usuario) == antes


@pytest.mark.parametrize(
    ("operacion", "error"),
    [
        (lambda u: u.deactivated(DESPUES + timedelta(days=1)), errors.AlreadyDeactivated),
        (lambda u: u.with_role("VIEWER"), errors.UserDeactivated),
        (lambda u: u.with_role("SUPERVISOR"), errors.UserDeactivated),
        (lambda u: u.without_role("SUPERVISOR"), errors.UserDeactivated),
        (lambda u: u.without_role("VIEWER"), errors.UserDeactivated),
        (lambda u: u.with_role("SUPERUSER"), errors.InvalidRole),
    ],
    ids=[
        "desactivar",
        "asignar",
        "asignar-repetido",
        "retirar",
        "retirar-no-asignado",
        "rol-invalido-primero",
    ],
)
def test_un_desactivado_esta_congelado(operacion, error):
    desactivado = alta().deactivated(DESPUES)
    antes = foto(desactivado)
    with pytest.raises(error):
        operacion(desactivado)
    assert foto(desactivado) == antes


def test_el_dominio_permite_retirar_admin_aunque_pueda_ser_el_ultimo_activo():
    # La protección del último ADMIN activo necesita a los demás usuarios: es del caso de uso.
    usuario = alta(roles=["ADMIN", "VIEWER"])
    assert usuario.without_role("ADMIN").roles == {Role.VIEWER}
    assert not usuario.deactivated(DESPUES).active
