"""Repositorio PostgreSQL de usuarios y roles con el caso de uso real.

Solo sobre una base temporal propia, migrada. Cada prueba parte de tablas vacías. Las escrituras
pasan por ``unit_of_work`` (confirma o revierte) y se observan desde otra conexión. No incluye las
pruebas de concurrencia. Al final, la sección de rollback y contrato de
entrega de la auditoría con base.
"""

import inspect
import traceback
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta, timezone
from types import MappingProxyType
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.modules.auth.adapters.postgres_user_repository import (
    ADMINISTRATION_LOCK_KEY,
    PostgresUserRepository,
)
from app.modules.auth.application.user_administration import UserAdministration
from app.modules.auth.domain import errors
from app.modules.auth.domain.roles import Role
from app.modules.auth.domain.user import User
from app.modules.auth.ports import AuditAction, UserRepository
from app.shared.clock import FixedClock
from tests.support.auth_fakes import AuditFailure, RecordingAudit
from tests.support.temp_database import temporary_database, upgrade
from tests.support.unit_of_work import shared_engine, unit_of_work

pytestmark = pytest.mark.database

AHORA = datetime(2026, 12, 10, 15, 0, tzinfo=UTC)
ANA = UUID("00000000-0000-0000-0000-000000000001")
LUIS = UUID("00000000-0000-0000-0000-000000000002")
OTRO = UUID("00000000-0000-0000-0000-000000000003")
NADIE = UUID("00000000-0000-0000-0000-000000000099")


@pytest.fixture(scope="module")
def base(database_settings):
    """Una base temporal propia para todo el módulo: se crea, se migra y se elimina al final."""
    with temporary_database(database_settings, prepare=upgrade) as database:
        yield database


@pytest.fixture(autouse=True)
def tablas_vacias(base):
    """Cada prueba parte sin usuarios ni roles (solo en la base temporal propia)."""
    with unit_of_work(base) as session:
        session.execute(text("DELETE FROM user_role"))
        session.execute(text("DELETE FROM app_user"))


@pytest.fixture
def observador(base):
    """Otra conexión, que solo ve lo confirmado."""
    with shared_engine(base).connect() as connection:
        yield connection


def usuario(user_id=ANA, email="ana@empresa.com", roles=("ADMIN",), now=AHORA, name="Ana López"):
    return User.register(user_id=user_id, email=email, full_name=name, roles=roles, now=now)


def sembrar(base, *usuarios):
    with unit_of_work(base) as session:
        repositorio = PostgresUserRepository(session)
        for nuevo in usuarios:
            repositorio.add(nuevo)


def servicio(session, reloj=AHORA, new_id=uuid4):
    return UserAdministration(
        PostgresUserRepository(session), RecordingAudit(), FixedClock(reloj), new_id
    )


def leer(base, user_id=None, email=None):
    with unit_of_work(base) as session:
        repositorio = PostgresUserRepository(session)
        return repositorio.get(user_id) if user_id else repositorio.find_by_email(email)


def contar(conexion, tabla):
    return conexion.execute(text(f"SELECT count(*) FROM {tabla}")).scalar_one()


def fila(conexion, user_id):
    return conexion.execute(
        text("SELECT active, deactivated_at, email, full_name, created_at FROM app_user WHERE id = :id"),
        {"id": user_id},
    ).one()


def roles_en_base(conexion, user_id):
    return set(
        conexion.execute(
            text("SELECT role FROM user_role WHERE user_id = :id"), {"id": user_id}
        ).scalars()
    )


# Alta y lectura.


def test_alta_con_un_rol_y_lectura_posterior(base, observador):
    sembrar(base, usuario(ANA, roles=("ADMIN",)))
    with unit_of_work(base) as session:
        creado = servicio(session, new_id=lambda: LUIS).create_user(
            ANA, "eva@empresa.com", "Eva Soto", ["SUPERVISOR"]
        )

    leido = leer(base, user_id=creado.id)
    assert leido == creado
    assert leido.roles == frozenset({Role.SUPERVISOR})
    assert leido.active
    assert leido.deactivated_at is None
    assert roles_en_base(observador, LUIS) == {"SUPERVISOR"}


def test_alta_con_dos_roles_y_lectura_por_correo(base):
    sembrar(base, usuario(ANA))
    with unit_of_work(base) as session:
        creado = servicio(session, new_id=lambda: LUIS).create_user(
            ANA, "eva@empresa.com", "Eva Soto", ["VIEWER", "SUPERVISOR"]
        )

    leido = leer(base, email="eva@empresa.com")
    assert leido == creado
    assert leido.roles == frozenset({Role.VIEWER, Role.SUPERVISOR})


def test_el_alta_normaliza_el_correo_y_la_lectura_lo_encuentra(base):
    sembrar(base, usuario(ANA))
    with unit_of_work(base) as session:
        servicio(session, new_id=lambda: LUIS).create_user(
            ANA, "  Eva.Soto@Empresa.COM ", "  Eva Soto ", ["VIEWER"]
        )
    leido = leer(base, email="eva.soto@empresa.com")
    assert leido.id == LUIS
    assert leido.full_name == "Eva Soto"


def test_la_fecha_de_creacion_se_guarda_y_se_lee_en_utc(base, observador):
    zona = timezone(timedelta(hours=-5))
    local = datetime(2026, 12, 10, 10, 0, tzinfo=zona)  # mismo instante que AHORA
    sembrar(base, usuario(ANA, now=local))

    leido = leer(base, user_id=ANA)
    assert leido.created_at == AHORA
    assert leido.created_at.utcoffset() == timedelta(0)
    assert fila(observador, ANA).created_at == AHORA


def test_leer_un_usuario_inexistente_devuelve_none(base):
    assert leer(base, user_id=NADIE) is None
    assert leer(base, email="nadie@empresa.com") is None


# Duplicados y altas rechazadas.


@pytest.mark.parametrize("correo", ["luis@empresa.com", "  LUIS@Empresa.com ", "\tluis@empresa.com\n"])
@pytest.mark.parametrize("desactivado", [False, True])
def test_un_correo_duplicado_se_rechaza_aunque_el_dueno_este_desactivado(
    base, observador, correo, desactivado
):
    sembrar(base, usuario(ANA), usuario(LUIS, "luis@empresa.com", roles=("VIEWER",)))
    if desactivado:
        with unit_of_work(base) as session:
            PostgresUserRepository(session).mark_deactivated(LUIS, AHORA)

    with pytest.raises(errors.EmailAlreadyRegistered):
        with unit_of_work(base) as session:
            servicio(session, new_id=lambda: OTRO).create_user(ANA, correo, "Otra Luis", ["VIEWER"])

    assert contar(observador, "app_user") == 2
    assert contar(observador, "user_role") == 2
    assert leer(base, user_id=OTRO) is None


def test_el_repositorio_traduce_solo_la_unicidad_del_correo(base, observador):
    sembrar(base, usuario(ANA, "ana@empresa.com"))
    repetido = usuario(OTRO, "ana@empresa.com", roles=("VIEWER",))

    with pytest.raises(errors.EmailAlreadyRegistered) as error:
        with unit_of_work(base) as session:
            PostgresUserRepository(session).add(repetido)

    # El error de la base contiene el correo: no puede quedar ni como causa ni como contexto.
    assert error.value.__cause__ is None
    assert error.value.__context__ is None
    for texto in (
        str(error.value),
        repr(error.value),
        repr(error.value.args),
        "".join(traceback.format_exception(error.value)),
    ):
        assert "ana@empresa.com" not in texto
    assert contar(observador, "app_user") == 1
    assert contar(observador, "user_role") == 1


@pytest.mark.parametrize(
    ("datos", "error"),
    [
        ({"email": "sin-arroba", "full_name": "Eva", "roles": ["VIEWER"]}, errors.InvalidEmail),
        ({"email": "eva@empresa.com", "full_name": "   ", "roles": ["VIEWER"]}, errors.InvalidFullName),
        ({"email": "eva@empresa.com", "full_name": "Eva", "roles": ["VIEWER", "X"]}, errors.InvalidRole),
        ({"email": "eva@empresa.com", "full_name": "Eva", "roles": []}, errors.RolesRequired),
        (
            {"email": "eva@empresa.com", "full_name": "Eva", "roles": ["VIEWER", "VIEWER"]},
            errors.RepeatedRole,
        ),
    ],
)
def test_un_alta_invalida_no_deja_registros(base, observador, datos, error):
    sembrar(base, usuario(ANA))

    with pytest.raises(error):
        with unit_of_work(base) as session:
            servicio(session, new_id=lambda: LUIS).create_user(ANA, **datos)

    assert contar(observador, "app_user") == 1
    assert contar(observador, "user_role") == 1
    assert leer(base, user_id=LUIS) is None


def test_un_nombre_de_200_caracteres_se_guarda_y_uno_de_201_no(base, observador):
    sembrar(base, usuario(ANA))
    largo = "Ñ" * 200
    with unit_of_work(base) as session:
        servicio(session, new_id=lambda: LUIS).create_user(ANA, "eva@empresa.com", largo, ["VIEWER"])
    assert leer(base, user_id=LUIS).full_name == largo
    assert fila(observador, LUIS).full_name == largo

    with pytest.raises(errors.InvalidFullName):
        with unit_of_work(base) as session:
            servicio(session, new_id=lambda: OTRO).create_user(
                ANA, "otra@empresa.com", "Ñ" * 201, ["VIEWER"]
            )
    assert leer(base, user_id=OTRO) is None


# Desactivar.


def test_desactivar_guarda_timestamptz_en_utc_y_conserva_el_resto(base, observador):
    sembrar(base, usuario(ANA), usuario(LUIS, "luis@empresa.com", roles=("VIEWER", "SUPERVISOR")))
    antes = leer(base, user_id=LUIS)
    zona = timezone(timedelta(hours=-5))
    local = datetime(2026, 12, 11, 9, 30, tzinfo=zona)

    with unit_of_work(base) as session:
        resultado = servicio(session, reloj=local).deactivate_user(ANA, LUIS)

    leido = leer(base, user_id=LUIS)
    assert leido == resultado
    assert not leido.active
    assert leido.deactivated_at == local
    assert leido.deactivated_at.utcoffset() == timedelta(0)
    assert (leido.email, leido.full_name, leido.roles, leido.created_at) == (
        antes.email,
        antes.full_name,
        antes.roles,
        antes.created_at,
    )
    assert roles_en_base(observador, LUIS) == {"VIEWER", "SUPERVISOR"}
    assert fila(observador, LUIS).deactivated_at == local


def test_active_y_deactivated_at_son_coherentes_en_la_base(base, observador):
    sembrar(base, usuario(ANA), usuario(LUIS, "luis@empresa.com", roles=("VIEWER",)))
    activo = fila(observador, LUIS)
    assert (activo.active, activo.deactivated_at) == (True, None)

    with unit_of_work(base) as session:
        PostgresUserRepository(session).mark_deactivated(LUIS, AHORA)
    baja = fila(observador, LUIS)
    assert (baja.active, baja.deactivated_at) == (False, AHORA)
    assert not leer(base, user_id=LUIS).active
    assert leer(base, user_id=ANA).active


def test_un_usuario_desactivado_se_puede_escribir_ya_desactivado_y_se_reconstruye(base, observador):
    baja = usuario(LUIS, "luis@empresa.com", roles=("VIEWER",)).deactivated(AHORA)
    sembrar(base, usuario(ANA), baja)

    assert (fila(observador, LUIS).active, fila(observador, LUIS).deactivated_at) == (False, AHORA)
    assert leer(base, user_id=LUIS) == baja


# Roles.


def test_asignar_conserva_los_roles_y_retirar_no_borra_al_usuario(base, observador):
    sembrar(base, usuario(ANA), usuario(LUIS, "luis@empresa.com", roles=("VIEWER",)))

    with unit_of_work(base) as session:
        servicio(session).assign_role(ANA, LUIS, "SUPERVISOR")
    assert roles_en_base(observador, LUIS) == {"VIEWER", "SUPERVISOR"}
    assert leer(base, user_id=LUIS).roles == frozenset({Role.VIEWER, Role.SUPERVISOR})

    with unit_of_work(base) as session:
        servicio(session).remove_role(ANA, LUIS, "VIEWER")
    assert roles_en_base(observador, LUIS) == {"SUPERVISOR"}
    assert contar(observador, "app_user") == 2
    leido = leer(base, user_id=LUIS)
    assert leido is not None and leido.roles == frozenset({Role.SUPERVISOR})
    assert leido.email == "luis@empresa.com" and leido.active


def test_el_ultimo_rol_no_se_retira_y_no_cambia_nada(base, observador):
    sembrar(base, usuario(ANA), usuario(LUIS, "luis@empresa.com", roles=("VIEWER",)))
    with pytest.raises(errors.LastRole):
        with unit_of_work(base) as session:
            servicio(session).remove_role(ANA, LUIS, "VIEWER")
    assert roles_en_base(observador, LUIS) == {"VIEWER"}


# Recuento de ADMIN activos.


def test_el_recuento_de_admin_activos_ignora_desactivados_y_otros_roles(base):
    sembrar(
        base,
        usuario(ANA, "ana@empresa.com", roles=("ADMIN", "VIEWER")),
        usuario(OTRO, "otro@empresa.com", roles=("ADMIN",)),
        usuario(LUIS, "luis@empresa.com", roles=("VIEWER", "SUPERVISOR")),
        usuario(UUID(int=4), "baja@empresa.com", roles=("ADMIN",)).deactivated(AHORA),
    )
    with unit_of_work(base) as session:
        repositorio = PostgresUserRepository(session)
        assert repositorio.count_active_admins() == 2
        repositorio.mark_deactivated(OTRO, AHORA)
        assert repositorio.count_active_admins() == 1
        repositorio.remove_role(ANA, Role.ADMIN)
        assert repositorio.count_active_admins() == 0


def test_el_repositorio_implementa_exactamente_el_puerto_y_no_borra_usuarios():
    def publicos(clase):
        return {n for n, f in inspect.getmembers(clase, inspect.isfunction) if not n.startswith("_")}

    assert publicos(PostgresUserRepository) == publicos(UserRepository)
    assert not [n for n in dir(PostgresUserRepository) if "delete" in n.lower()]


# Candado de administración.


def candados(conexion):
    clave_alta, clave_baja = ADMINISTRATION_LOCK_KEY >> 32, ADMINISTRATION_LOCK_KEY & 0xFFFFFFFF
    return conexion.execute(
        text(
            "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory' AND granted "
            "AND database = (SELECT oid FROM pg_database WHERE datname = current_database()) "
            "AND classid::bigint = :alta AND objid::bigint = :baja AND objsubid = 1"
        ),
        {"alta": clave_alta, "baja": clave_baja},
    ).scalar_one()


def test_el_candado_es_visible_en_pg_locks_y_se_libera_al_terminar(base, observador):
    assert candados(observador) == 0
    with unit_of_work(base) as session:
        PostgresUserRepository(session).lock_administration()
        assert candados(observador) == 1
        # Tomarlo otra vez en la misma transacción no lo duplica.
        PostgresUserRepository(session).lock_administration()
        assert candados(observador) == 1
    assert candados(observador) == 0


def test_el_candado_se_libera_tambien_al_revertir(base, observador):
    with pytest.raises(RuntimeError, match="forzado"):
        with unit_of_work(base) as session:
            PostgresUserRepository(session).lock_administration()
            assert candados(observador) == 1
            raise RuntimeError("forzado")
    assert candados(observador) == 0


# Errores de base ajenos al correo.


def test_un_identificador_repetido_se_propaga_sin_traducir(base, observador):
    sembrar(base, usuario(ANA, "ana@empresa.com"))
    with pytest.raises(IntegrityError) as error:
        with unit_of_work(base) as session:
            PostgresUserRepository(session).add(usuario(ANA, "otra@empresa.com", roles=("VIEWER",)))
    assert error.value.orig.diag.constraint_name == "pk_app_user"
    assert contar(observador, "app_user") == 1


def test_un_rol_repetido_se_propaga_sin_traducir(base, observador):
    sembrar(base, usuario(ANA))
    with pytest.raises(IntegrityError) as repetido:
        with unit_of_work(base) as session:
            PostgresUserRepository(session).add_role(ANA, Role.ADMIN)
    assert repetido.value.orig.diag.constraint_name == "pk_user_role"
    assert contar(observador, "user_role") == 1


# Usuario inexistente: el mismo UserNotFound que el doble en memoria (test_no_cambia_usuarios_inexistentes).


@pytest.mark.parametrize(
    "cambio",
    [
        lambda r: r.mark_deactivated(NADIE, AHORA),
        lambda r: r.add_role(NADIE, Role.VIEWER),
        lambda r: r.remove_role(NADIE, Role.VIEWER),
    ],
    ids=["desactivar", "asignar", "retirar"],
)
def test_cambiar_un_usuario_inexistente_es_user_not_found_y_no_cambia_nada(
    base, observador, cambio
):
    sembrar(base, usuario(ANA))
    with pytest.raises(errors.UserNotFound):
        with unit_of_work(base) as session:
            cambio(PostgresUserRepository(session))
    assert contar(observador, "app_user") == 1
    assert contar(observador, "user_role") == 1
    assert leer(base, user_id=NADIE) is None
    assert leer(base, user_id=ANA) == usuario(ANA)


def test_retirar_un_rol_no_asignado_de_un_usuario_existente_no_falla_ni_cambia_nada(
    base, observador
):
    sembrar(base, usuario(ANA, roles=("ADMIN", "VIEWER")))
    with unit_of_work(base) as session:
        PostgresUserRepository(session).remove_role(ANA, Role.SUPERVISOR)
    assert roles_en_base(observador, ANA) == {"ADMIN", "VIEWER"}


# Frontera de transacción de las pruebas.


def test_unit_of_work_confirma_al_terminar_bien_y_no_antes(base, observador):
    with unit_of_work(base) as session:
        PostgresUserRepository(session).add(usuario(ANA))
        # El repositorio no confirma: desde otra conexión todavía no existe.
        assert contar(observador, "app_user") == 0
    assert contar(observador, "app_user") == 1
    assert contar(observador, "user_role") == 1


def test_unit_of_work_revierte_ante_una_excepcion_y_la_propaga(base, observador):
    error = RuntimeError("fallo de la prueba")
    with pytest.raises(RuntimeError) as capturado:
        with unit_of_work(base) as session:
            PostgresUserRepository(session).add(usuario(ANA))
            raise error
    assert capturado.value is error
    assert contar(observador, "app_user") == 0
    assert contar(observador, "user_role") == 0


def test_unit_of_work_cierra_la_sesion_y_no_deja_conexiones_en_uso(base):
    with unit_of_work(base) as session:
        PostgresUserRepository(session).add(usuario(ANA))
    assert not session.in_transaction()
    assert len(base.engines) == 1
    assert all(motor.pool.checkedout() == 0 for motor in base.engines)

    with pytest.raises(RuntimeError):
        with unit_of_work(base) as session:
            session.execute(text("SELECT 1"))
            raise RuntimeError("forzado")
    assert not session.in_transaction()
    assert all(motor.pool.checkedout() == 0 for motor in base.engines)


# Criterios 18, 19 y 20: rollback y contrato de entrega de la auditoría con base.
#
# Las cuatro operaciones (crear, desactivar, asignar y retirar rol) se ejecutan con el caso de uso
# real y el repositorio PostgreSQL dentro de ``unit_of_work``. El estado se observa siempre con
# lecturas directas (SQL propio, sin pasar por el repositorio), de modo que observar no toma nunca
# el candado administrativo. Nada de esto usa hilos ni pausas: el orden lo fija el propio flujo
# (el puerto de auditoría se invoca después de escribir y antes de confirmar).

RELOJ = datetime(2026, 12, 18, 10, 30, tzinfo=UTC)  # distinto del instante de las semillas
BAJA = UUID(int=4)
EVA = UUID(int=5)
SOLO = UUID(int=6)
LIMITE_SQL_MS = 8000  # toda transacción de este bloque corta antes de colgarse


def acotar(conexion) -> None:
    """Primera sentencia de cada transacción de las pruebas de rollback: la base corta lo que dure más."""
    conexion.execute(text(f"SET LOCAL lock_timeout = {LIMITE_SQL_MS}"))
    conexion.execute(text(f"SET LOCAL statement_timeout = {LIMITE_SQL_MS}"))


_ESTADO = text(
    "SELECT u.id, u.email, u.full_name, u.active, u.created_at, u.deactivated_at, r.role "
    "FROM app_user u LEFT JOIN user_role r ON r.user_id = u.id ORDER BY u.id"
)


def estado_de(ejecutor) -> dict:
    """Id -> (correo, nombre, activo, alta, baja, roles ordenados) con una lectura directa (sin candado).

    ``ejecutor`` es la sesión o la conexión desde la que se quiere observar.
    """
    filas: dict[UUID, list] = {}
    for user_id, correo, nombre, activo, alta, baja, rol in ejecutor.execute(_ESTADO).all():
        datos = filas.setdefault(UUID(str(user_id)), [correo, nombre, activo, alta, baja, []])
        if rol is not None:
            datos[5].append(rol)
    # Los roles se ordenan aquí, en Python: el estado observado no depende de la colación de la base.
    return {i: (*datos[:5], tuple(sorted(datos[5]))) for i, datos in filas.items()}


def estado_externo(base) -> dict:
    """El estado visto desde una conexión nueva e independiente: solo lo confirmado."""
    with shared_engine(base).connect() as conexion:
        acotar(conexion)
        return estado_de(conexion)


def sembrar_t12(base) -> dict:
    """ANA (ADMIN y VIEWER), LUIS (dos roles), BAJA (desactivada) y SOLO (un único rol)."""
    sembrar(
        base,
        usuario(ANA, "ana@empresa.com", roles=("ADMIN", "VIEWER")),
        usuario(LUIS, "luis@empresa.com", roles=("VIEWER", "SUPERVISOR")),
        usuario(BAJA, "baja@empresa.com", roles=("VIEWER",)).deactivated(AHORA),
        usuario(SOLO, "solo@empresa.com", roles=("VIEWER",)),
    )
    previo = estado_externo(base)
    assert set(previo) == {ANA, LUIS, BAJA, SOLO}
    return previo


def recursos_liberados(base) -> None:
    """Terminada la transacción de la operación: el candado está libre y no quedan conexiones."""
    with shared_engine(base).connect() as conexion:
        try:
            acotar(conexion)
            obtenido = conexion.execute(
                text("SELECT pg_try_advisory_xact_lock(CAST(:clave AS bigint))"),
                {"clave": ADMINISTRATION_LOCK_KEY},
            ).scalar_one()
        finally:
            # Terminar la transacción observadora suelta el candado que esta comprobación tomó.
            conexion.rollback()
    assert obtenido is True, "El candado administrativo seguía retenido tras la operación."
    with shared_engine(base).connect() as conexion:
        acotar(conexion)
        assert candados(conexion) == 0, "Quedó un candado administrativo concedido."
    assert all(motor.pool.checkedout() == 0 for motor in base.engines)


class AuditoriaObservadora:
    """Puerto de auditoría de prueba: anota el evento y qué se ve en ese momento.

    Se invoca después de escribir y antes de confirmar. Guarda lo que ve la misma sesión
    transaccional y lo que ve una conexión independiente; la prueba lo comprueba al terminar. Si
    se le da ``falla``, la lanza después de anotar (es decir, después de escribir).
    """

    def __init__(self, base, falla: BaseException | None = None):
        self._base = base
        self._falla = falla
        self.sesion = None
        self.eventos: list = []
        self.vista_sesion: dict | None = None
        self.vista_externa: dict | None = None

    def record(self, event) -> None:
        self.eventos.append(event)
        self.vista_sesion = estado_de(self.sesion)
        self.vista_externa = estado_externo(self._base)
        if self._falla is not None:
            raise self._falla


def plano(valor):
    """Una estructura de auditoría (solo lectura) como diccionarios y listas, para comparar."""
    if isinstance(valor, MappingProxyType | dict):
        return {clave: plano(item) for clave, item in valor.items()}
    if isinstance(valor, tuple | list):
        return [plano(item) for item in valor]
    return valor


def _con_baja(estado: dict, user_id: UUID) -> dict:
    correo, nombre, _, alta, _, roles = estado[user_id]
    return {**estado, user_id: (correo, nombre, False, alta, RELOJ, roles)}


def _con_roles(estado: dict, user_id: UUID, roles: tuple) -> dict:
    correo, nombre, activo, alta, baja, _ = estado[user_id]
    return {**estado, user_id: (correo, nombre, activo, alta, baja, roles)}


@dataclass(frozen=True)
class Operacion:
    nombre: str
    ejecutar: Callable  # (servicio, motivo) -> resultado
    accion: AuditAction
    entidad: str
    entidad_id: UUID
    anterior: dict | None
    nuevo: dict
    tras: Callable  # estado previo -> estado esperado tras confirmar
    crea_usuario: bool = False


OPERACIONES = [
    Operacion(
        "crear",
        lambda s, m: s.create_user(ANA, "eva@empresa.com", "Eva Soto", ["VIEWER", "SUPERVISOR"], m),
        AuditAction.USER_CREATED,
        "app_user",
        EVA,
        None,
        {
            "email": "eva@empresa.com",
            "full_name": "Eva Soto",
            "active": True,
            "roles": ["SUPERVISOR", "VIEWER"],
        },
        lambda e: {
            **e,
            EVA: ("eva@empresa.com", "Eva Soto", True, RELOJ, None, ("SUPERVISOR", "VIEWER")),
        },
        crea_usuario=True,
    ),
    Operacion(
        "desactivar",
        lambda s, m: s.deactivate_user(ANA, LUIS, m),
        AuditAction.USER_DEACTIVATED,
        "app_user",
        LUIS,
        {"active": True},
        {"active": False},
        lambda e: _con_baja(e, LUIS),
    ),
    Operacion(
        "asignar",
        lambda s, m: s.assign_role(ANA, LUIS, "FORMULA_ADMIN", m),
        AuditAction.ROLE_ASSIGNED,
        "user_role",
        LUIS,
        {"roles": ["SUPERVISOR", "VIEWER"]},
        {"roles": ["FORMULA_ADMIN", "SUPERVISOR", "VIEWER"]},
        lambda e: _con_roles(e, LUIS, ("FORMULA_ADMIN", "SUPERVISOR", "VIEWER")),
    ),
    Operacion(
        "retirar",
        lambda s, m: s.remove_role(ANA, LUIS, "VIEWER", m),
        AuditAction.ROLE_REMOVED,
        "user_role",
        LUIS,
        {"roles": ["SUPERVISOR", "VIEWER"]},
        {"roles": ["SUPERVISOR"]},
        lambda e: _con_roles(e, LUIS, ("SUPERVISOR",)),
    ),
]
MOTIVOS = [("  motivo de prueba  ", "motivo de prueba"), (None, None)]


def ejecutar_operacion(base, operacion: Operacion, auditoria, motivo):
    """La operación con el caso de uso real, en una transacción propia de ``unit_of_work``."""
    with unit_of_work(base) as session:
        acotar(session)
        auditoria.sesion = session
        administracion = UserAdministration(
            PostgresUserRepository(session), auditoria, FixedClock(RELOJ), lambda: EVA
        )
        return operacion.ejecutar(administracion, motivo)


@pytest.mark.parametrize("operacion", OPERACIONES, ids=lambda o: o.nombre)
def test_si_la_auditoria_falla_la_operacion_se_revierte_y_la_excepcion_llega(base, operacion):
    previo = sembrar_t12(base)
    fallo = AuditFailure("fallo del puerto de auditoría")
    auditoria = AuditoriaObservadora(base, falla=fallo)

    with pytest.raises(AuditFailure) as capturado:
        ejecutar_operacion(base, operacion, auditoria, "motivo")

    assert capturado.value is fallo  # la misma excepción, sin capturar ni traducir
    assert len(auditoria.eventos) == 1
    # El fallo llegó después de escribir: la propia sesión ya veía el cambio...
    assert auditoria.vista_sesion == operacion.tras(previo)
    # ...que otra conexión no veía.
    assert auditoria.vista_externa == previo

    # Ya fuera de unit_of_work, desde otra conexión: exactamente el estado anterior.
    despues = estado_externo(base)
    assert despues == previo
    if operacion.crea_usuario:
        assert EVA not in despues
        with shared_engine(base).connect() as conexion:
            acotar(conexion)
            assert conexion.execute(
                text("SELECT count(*) FROM user_role WHERE user_id = :id"), {"id": EVA}
            ).scalar_one() == 0
    else:
        # Rollback no es ausencia del usuario: sigue ahí, con los mismos datos y roles.
        assert despues[LUIS] == previo[LUIS]
    recursos_liberados(base)


@pytest.mark.parametrize(("motivo", "normalizado"), MOTIVOS, ids=["con-motivo", "sin-motivo"])
@pytest.mark.parametrize("operacion", OPERACIONES, ids=lambda o: o.nombre)
def test_el_evento_se_entrega_despues_de_escribir_y_antes_de_confirmar(
    base, operacion, motivo, normalizado
):
    previo = sembrar_t12(base)
    auditoria = AuditoriaObservadora(base)

    ejecutar_operacion(base, operacion, auditoria, motivo)

    assert len(auditoria.eventos) == 1
    # Dentro de ``record``: la misma sesión ve el cambio; otra conexión sigue viendo el previo.
    assert auditoria.vista_sesion == operacion.tras(previo)
    assert auditoria.vista_externa == previo
    # Tras confirmar, otra conexión ve el cambio confirmado.
    assert estado_externo(base) == operacion.tras(previo)

    evento = auditoria.eventos[0]
    assert evento.actor_id == ANA
    assert evento.at == RELOJ
    assert evento.action is operacion.accion
    assert evento.entity == operacion.entidad
    assert evento.entity_id == operacion.entidad_id
    assert plano(evento.old_value) == operacion.anterior
    assert plano(evento.new_value) == operacion.nuevo
    assert evento.reason == normalizado
    recursos_liberados(base)


RECHAZOS = [
    ("crear-correo-repetido", lambda s: s.create_user(ANA, "luis@empresa.com", "Otro", ["VIEWER"]), errors.EmailAlreadyRegistered),
    ("crear-correo-invalido", lambda s: s.create_user(ANA, "sin-arroba", "Otro", ["VIEWER"]), errors.InvalidEmail),
    ("crear-autor-sin-admin", lambda s: s.create_user(SOLO, "eva@empresa.com", "Eva", ["VIEWER"]), errors.NotAuthorized),
    ("desactivar-inexistente", lambda s: s.deactivate_user(ANA, NADIE), errors.UserNotFound),
    ("desactivar-ya-desactivado", lambda s: s.deactivate_user(ANA, BAJA), errors.AlreadyDeactivated),
    ("desactivar-ultimo-admin", lambda s: s.deactivate_user(ANA, ANA), errors.LastActiveAdmin),
    ("desactivar-autor-desactivado", lambda s: s.deactivate_user(BAJA, LUIS), errors.NotAuthorized),
    ("asignar-inexistente", lambda s: s.assign_role(ANA, NADIE, "VIEWER"), errors.UserNotFound),
    ("asignar-repetido", lambda s: s.assign_role(ANA, LUIS, "VIEWER"), errors.RoleAlreadyAssigned),
    ("asignar-a-desactivado", lambda s: s.assign_role(ANA, BAJA, "SUPERVISOR"), errors.UserDeactivated),
    ("asignar-rol-invalido", lambda s: s.assign_role(ANA, LUIS, "X"), errors.InvalidRole),
    ("retirar-inexistente", lambda s: s.remove_role(ANA, NADIE, "VIEWER"), errors.UserNotFound),
    ("retirar-no-asignado", lambda s: s.remove_role(ANA, LUIS, "ADMIN"), errors.RoleNotAssigned),
    ("retirar-ultimo-rol", lambda s: s.remove_role(ANA, SOLO, "VIEWER"), errors.LastRole),
    ("retirar-ultimo-admin", lambda s: s.remove_role(ANA, ANA, "ADMIN"), errors.LastActiveAdmin),
    ("retirar-a-desactivado", lambda s: s.remove_role(ANA, BAJA, "VIEWER"), errors.UserDeactivated),
]


@pytest.mark.parametrize(
    ("llamada", "error"), [(r[1], r[2]) for r in RECHAZOS], ids=[r[0] for r in RECHAZOS]
)
def test_un_rechazo_no_entrega_evento_ni_cambia_la_base(base, llamada, error):
    previo = sembrar_t12(base)
    auditoria = AuditoriaObservadora(base)

    with pytest.raises(errors.AuthError) as capturado:
        with unit_of_work(base) as session:
            acotar(session)
            auditoria.sesion = session
            llamada(
                UserAdministration(
                    PostgresUserRepository(session), auditoria, FixedClock(RELOJ), lambda: EVA
                )
            )

    assert type(capturado.value) is error  # el rechazo concreto, no uno cualquiera
    assert auditoria.eventos == []
    assert estado_externo(base) == previo
    recursos_liberados(base)
