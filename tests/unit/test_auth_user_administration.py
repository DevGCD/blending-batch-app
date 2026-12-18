"""Casos de uso de usuarios y roles con dobles.

Primera sección: contrato de los puertos, del evento de auditoría y de los dobles.
Segunda: arranque común y alta (`create_user`).
"""

import ast
import inspect
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from app.modules.auth.application.user_administration import UserAdministration
from app.modules.auth.domain import errors
from app.modules.auth.domain.roles import Role
from app.modules.auth.domain.user import User
from app.modules.auth.ports import AuditAction, AuditEvent, AuditPort, UserRepository
from app.shared.clock import FixedClock
from tests.support.auth_fakes import (
    AuditFailure,
    BlockingAudit,
    FailingAudit,
    InMemoryUserRepository,
    RecordingAudit,
)

AHORA = datetime(2026, 12, 10, 15, 0, tzinfo=UTC)
ANA = UUID("00000000-0000-0000-0000-000000000001")
LUIS = UUID("00000000-0000-0000-0000-000000000002")
NADIE = UUID("00000000-0000-0000-0000-000000000099")


def usuario(user_id=ANA, email="ana@empresa.com", roles=("SUPERVISOR",)):
    return User.register(
        user_id=user_id, email=email, full_name="Ana López", roles=roles, now=AHORA
    )


def evento(**cambios):
    datos = {
        "actor_id": ANA,
        "at": AHORA,
        "action": AuditAction.ROLE_ASSIGNED,
        "entity": "user_role",
        "entity_id": LUIS,
        "old_value": {"roles": ["VIEWER"]},
        "new_value": {"roles": ["ADMIN", "VIEWER"]},
    }
    return AuditEvent(**(datos | cambios))


# Puertos.

OPERACIONES = {
    "lock_administration": [],
    "get": ["user_id"],
    "find_by_email": ["email"],
    "count_active_admins": [],
    "add": ["user"],
    "mark_deactivated": ["user_id", "at"],
    "add_role": ["user_id", "role"],
    "remove_role": ["user_id", "role"],
}


def metodos_publicos(clase):
    return {
        nombre: list(inspect.signature(valor).parameters)[1:]
        for nombre, valor in vars(clase).items()
        if not nombre.startswith("_") and inspect.isfunction(valor)
    }


def test_el_repositorio_tiene_exactamente_las_operaciones_del_plan_y_ningun_borrado():
    # `remove_role` retira una asignación; no hay ninguna operación que borre usuarios.
    assert metodos_publicos(UserRepository) == OPERACIONES


def test_el_repositorio_en_memoria_ofrece_las_mismas_operaciones_y_firmas():
    publicos = metodos_publicos(InMemoryUserRepository)
    assert publicos == OPERACIONES


@pytest.mark.parametrize(
    "doble", [AuditPort, RecordingAudit, FailingAudit, BlockingAudit]
)
def test_la_auditoria_y_sus_dobles_reciben_un_evento(doble):
    assert metodos_publicos(doble)["record"] == ["event"]


# Evento de auditoría.


def test_el_evento_tiene_los_campos_del_plan():
    assert [campo.name for campo in fields(AuditEvent)] == [
        "actor_id",
        "at",
        "action",
        "entity",
        "entity_id",
        "old_value",
        "new_value",
        "reason",
    ]


def test_hay_exactamente_cuatro_acciones():
    assert [a.value for a in AuditAction] == [
        "USER_CREATED",
        "USER_DEACTIVATED",
        "ROLE_ASSIGNED",
        "ROLE_REMOVED",
    ]


def test_el_motivo_es_opcional_y_el_valor_anterior_puede_ser_nulo():
    creado = evento(action=AuditAction.USER_CREATED, entity="app_user", old_value=None)
    assert creado.reason is None
    assert creado.old_value is None
    assert evento(reason="Baja voluntaria").reason == "Baja voluntaria"


@pytest.mark.parametrize("campo", [campo.name for campo in fields(AuditEvent)])
def test_no_se_puede_reasignar_ningun_campo_del_evento(campo):
    with pytest.raises(FrozenInstanceError):
        setattr(evento(), campo, None)


@pytest.mark.parametrize("campo", ["old_value", "new_value"])
def test_los_valores_del_evento_no_se_pueden_alterar_ni_por_dentro(campo):
    registrado = evento(**{campo: {"roles": ["VIEWER"], "detalle": {"activo": True}}})
    valor = getattr(registrado, campo)
    with pytest.raises(TypeError):
        valor["roles"] = []
    with pytest.raises(TypeError):
        del valor["roles"]
    with pytest.raises(TypeError):
        valor["detalle"]["activo"] = False
    with pytest.raises(TypeError):
        valor["roles"][0] = "ADMIN"
    assert not hasattr(valor["roles"], "append")


def test_cambiar_las_colecciones_originales_no_cambia_el_evento():
    roles = ["VIEWER"]
    detalle = {"activo": True}
    original = {"roles": roles, "detalle": detalle, "lista": [detalle]}
    registrado = evento(old_value=original, new_value=original)

    roles.append("ADMIN")
    detalle["activo"] = False
    original["nuevo"] = 1

    esperado = {
        "roles": ("VIEWER",),
        "detalle": {"activo": True},
        "lista": ({"activo": True},),
    }
    assert registrado.old_value == esperado
    assert registrado.new_value == esperado


@pytest.mark.parametrize("valor", [{"roles": {"ADMIN"}}, {"x": bytearray(b"a")}, {"x": object()}])
def test_el_evento_rechaza_valores_que_no_son_json(valor):
    with pytest.raises(TypeError):
        evento(new_value=valor)


# Repositorio en memoria.


def test_guarda_y_encuentra_por_identificador_y_por_correo():
    repositorio = InMemoryUserRepository()
    ana = usuario()
    repositorio.add(ana)
    assert repositorio.get(ANA) == ana
    assert repositorio.find_by_email("ana@empresa.com") == ana
    assert repositorio.get(NADIE) is None
    assert repositorio.find_by_email("otro@empresa.com") is None


@pytest.mark.parametrize("desactivado", [False, True])
def test_rechaza_un_correo_repetido_aunque_el_primero_este_desactivado(desactivado):
    repositorio = InMemoryUserRepository()
    repositorio.add(usuario())
    if desactivado:
        repositorio.mark_deactivated(ANA, AHORA)
    antes = repositorio.get(ANA)

    with pytest.raises(errors.EmailAlreadyRegistered):
        repositorio.add(usuario(user_id=LUIS, email=" ANA@empresa.com "))

    assert repositorio.get(ANA) == antes
    assert repositorio.get(LUIS) is None


def test_un_identificador_repetido_no_sustituye_al_usuario():
    repositorio = InMemoryUserRepository()
    repositorio.add(usuario())
    with pytest.raises(ValueError):
        repositorio.add(usuario(email="otro@empresa.com"))
    assert repositorio.get(ANA) == usuario()


@pytest.mark.parametrize(
    "cambio",
    [
        lambda r: r.mark_deactivated(NADIE, AHORA),
        lambda r: r.add_role(NADIE, Role.ADMIN),
        lambda r: r.remove_role(NADIE, Role.ADMIN),
    ],
    ids=["desactivar", "asignar", "retirar"],
)
def test_no_cambia_usuarios_inexistentes(cambio):
    repositorio = InMemoryUserRepository()
    repositorio.add(usuario())
    with pytest.raises(errors.UserNotFound):
        cambio(repositorio)
    assert repositorio.get(NADIE) is None
    assert repositorio.get(ANA) == usuario()


def test_desactivar_conserva_al_usuario_con_su_fecha():
    repositorio = InMemoryUserRepository()
    repositorio.add(usuario())
    despues = AHORA + timedelta(days=1)

    repositorio.mark_deactivated(ANA, despues)

    guardado = repositorio.get(ANA)
    assert not guardado.active
    assert guardado.deactivated_at == despues
    assert guardado.roles == {Role.SUPERVISOR}


def test_asignar_y_retirar_cambian_solo_los_roles():
    repositorio = InMemoryUserRepository()
    repositorio.add(usuario())

    repositorio.add_role(ANA, Role.ADMIN)
    assert repositorio.get(ANA).roles == {Role.SUPERVISOR, Role.ADMIN}

    repositorio.remove_role(ANA, Role.SUPERVISOR)
    assert repositorio.get(ANA).roles == {Role.ADMIN}
    assert repositorio.get(ANA).email == "ana@empresa.com"


def test_cuenta_solo_administradores_activos():
    repositorio = InMemoryUserRepository()
    repositorio.lock_administration()
    assert repositorio.count_active_admins() == 0
    repositorio.add(usuario(roles=["ADMIN", "VIEWER"]))
    repositorio.add(usuario(user_id=LUIS, email="luis@empresa.com", roles=["ADMIN"]))
    repositorio.add(usuario(user_id=NADIE, email="eva@empresa.com", roles=["VIEWER"]))
    assert repositorio.count_active_admins() == 2
    repositorio.mark_deactivated(LUIS, AHORA)
    assert repositorio.count_active_admins() == 1


# Dobles de auditoría.


def test_la_auditoria_que_registra_conserva_el_orden():
    auditoria = RecordingAudit()
    primero, segundo = evento(), evento(action=AuditAction.ROLE_REMOVED)
    auditoria.record(primero)
    auditoria.record(segundo)
    assert auditoria.events == [primero, segundo]


def test_la_auditoria_que_falla_lanza_su_excepcion():
    with pytest.raises(AuditFailure):
        FailingAudit().record(evento())


def test_la_auditoria_que_bloquea_retiene_hasta_que_se_libera():
    auditoria = BlockingAudit(timeout=5)
    registrado = evento()
    with ThreadPoolExecutor(max_workers=1) as hilos:
        try:
            tarea = hilos.submit(auditoria.record, registrado)
            auditoria.wait_until_blocked()
            assert not tarea.done()
            assert auditoria.events == []
        finally:
            auditoria.release()
        assert tarea.result(timeout=5) is None
    assert auditoria.events == [registrado]


def test_si_nadie_la_libera_falla_en_lugar_de_colgarse():
    auditoria = BlockingAudit(timeout=0.05)
    with ThreadPoolExecutor(max_workers=1) as hilos:
        try:
            tarea = hilos.submit(auditoria.record, evento())
            with pytest.raises(TimeoutError, match="Nadie liberó"):
                tarea.result(timeout=5)
        finally:
            auditoria.release()
    assert auditoria.events == []


def test_esperar_un_bloqueo_que_no_llega_tiene_limite():
    with pytest.raises(TimeoutError, match="Nadie llegó"):
        BlockingAudit(timeout=0.05).wait_until_blocked()


# Alta.

OTRO = UUID("00000000-0000-0000-0000-000000000003")


class Bitacora(list):
    """Orden de las llamadas a los colaboradores."""


class Espia:
    """Registra en la bitácora cada llamada a un método del colaborador."""

    def __init__(self, real, bitacora, nombre):
        self._real = real
        self._bitacora = bitacora
        self._nombre = nombre

    def __getattr__(self, metodo):
        destino = getattr(self._real, metodo)

        def llamada(*args, **kwargs):
            self._bitacora.append(f"{self._nombre}.{metodo}")
            return destino(*args, **kwargs)

        return llamada


class RelojQueAvanza:
    """Cada lectura devuelve un instante distinto: delata las lecturas de más."""

    def __init__(self, bitacora):
        self.lecturas = 0
        self._bitacora = bitacora

    def now(self):
        self._bitacora.append("clock.now")
        self.lecturas += 1
        return AHORA + timedelta(seconds=self.lecturas)


class Sistema:
    def __init__(self, auditoria=None):
        self.bitacora = Bitacora()
        self.repositorio = InMemoryUserRepository()
        self.repositorio.add(usuario(ANA, "ana@empresa.com", roles=("ADMIN",)))
        self.repositorio.add(usuario(LUIS, "luis@empresa.com", roles=("VIEWER",)))
        self.auditoria = auditoria if auditoria is not None else RecordingAudit()
        self.reloj = RelojQueAvanza(self.bitacora)
        self.generados = 0
        self.servicio = UserAdministration(
            Espia(self.repositorio, self.bitacora, "repo"),
            Espia(self.auditoria, self.bitacora, "audit"),
            self.reloj,
            self._nuevo_id,
        )

    def _nuevo_id(self):
        self.bitacora.append("id.new")
        self.generados += 1
        return UUID(int=1000 + self.generados)

    def crear(self, **cambios):
        datos = {
            "actor_id": ANA,
            "email": "eva@empresa.com",
            "full_name": "Eva Soto",
            "roles": ["SUPERVISOR"],
        }
        return self.servicio.create_user(**(datos | cambios))

    def sin_cambios(self):
        """Solo siguen los dos usuarios iniciales y no hubo ningún evento."""
        assert self.repositorio.get(UUID(int=1001)) is None
        assert self.repositorio.find_by_email("eva@empresa.com") is None
        assert self.auditoria.events == []


def test_el_alta_crea_un_usuario_activo_con_un_rol():
    sistema = Sistema()
    creado = sistema.crear()
    assert creado.id == UUID(int=1001)
    assert creado.email == "eva@empresa.com"
    assert creado.full_name == "Eva Soto"
    assert creado.roles == {Role.SUPERVISOR}
    assert creado.active
    assert creado.deactivated_at is None
    assert sistema.repositorio.get(creado.id) == creado


def test_el_alta_admite_varios_roles_y_usa_el_instante_del_reloj():
    reloj = FixedClock(AHORA)
    repositorio = InMemoryUserRepository()
    repositorio.add(usuario(ANA, roles=("ADMIN",)))
    servicio = UserAdministration(repositorio, RecordingAudit(), reloj, lambda: LUIS)
    creado = servicio.create_user(ANA, "eva@empresa.com", "Eva Soto", ["VIEWER", "ADMIN"])
    assert creado.id == LUIS
    assert creado.roles == {Role.VIEWER, Role.ADMIN}
    assert creado.created_at == AHORA


def test_el_id_por_defecto_es_un_uuid_nuevo_en_cada_alta():
    repositorio = InMemoryUserRepository()
    repositorio.add(usuario(ANA, roles=("ADMIN",)))
    servicio = UserAdministration(repositorio, RecordingAudit(), FixedClock(AHORA))
    primero = servicio.create_user(ANA, "a@empresa.com", "A", ["VIEWER"])
    segundo = servicio.create_user(ANA, "b@empresa.com", "B", ["VIEWER"])
    assert isinstance(primero.id, UUID)
    assert primero.id != segundo.id


def test_el_alta_normaliza_correo_y_nombre():
    creado = Sistema().crear(email="  Eva+X@Empresa.com ", full_name="  José Ñandú López  ")
    assert creado.email == "eva+x@empresa.com"
    assert creado.full_name == "José Ñandú López"


@pytest.mark.parametrize(
    "correo",
    ["luis@empresa.com", "LUIS@empresa.com", "  Luis@Empresa.com ", "\tluis@empresa.com\n"],
)
@pytest.mark.parametrize("desactivado", [False, True])
def test_un_correo_ya_registrado_se_rechaza_aunque_el_dueno_este_desactivado(
    correo, desactivado
):
    sistema = Sistema()
    if desactivado:
        sistema.repositorio.mark_deactivated(LUIS, AHORA)
    antes = sistema.repositorio.get(LUIS)

    with pytest.raises(errors.EmailAlreadyRegistered):
        sistema.crear(email=correo)

    assert sistema.repositorio.get(LUIS) == antes
    assert sistema.repositorio.get(UUID(int=1001)) is None
    assert sistema.auditoria.events == []
    assert "repo.add" not in sistema.bitacora


# Autorización (D-1).


def _autores():
    desactivado = usuario(OTRO, "baja@empresa.com", roles=("ADMIN",)).deactivated(AHORA)
    return [
        pytest.param(None, id="inexistente"),
        pytest.param(desactivado, id="admin-desactivado"),
        pytest.param(usuario(OTRO, "a@empresa.com", roles=("SUPERVISOR",)), id="SUPERVISOR"),
        pytest.param(usuario(OTRO, "b@empresa.com", roles=("FORMULA_ADMIN",)), id="FORMULA_ADMIN"),
        pytest.param(
            usuario(OTRO, "c@empresa.com", roles=("RELEASE_APPROVER",)), id="RELEASE_APPROVER"
        ),
        pytest.param(usuario(OTRO, "d@empresa.com", roles=("VIEWER",)), id="VIEWER"),
        pytest.param(
            usuario(OTRO, "e@empresa.com", roles=("SUPERVISOR", "VIEWER")), id="varios-sin-ADMIN"
        ),
    ]


@pytest.mark.parametrize("autor", _autores())
def test_un_autor_que_no_es_admin_activo_se_rechaza_con_el_mismo_error(autor):
    sistema = Sistema()
    if autor is not None:
        sistema.repositorio.add(autor)
    mensajes = set()

    with pytest.raises(errors.NotAuthorized) as exc:
        sistema.crear(actor_id=OTRO)
    mensajes.add(str(exc.value))

    assert mensajes == {errors.NotAuthorized.message}
    sistema.sin_cambios()
    # Rechazado el autor no se lee el reloj ni se genera un identificador.
    assert sistema.reloj.lecturas == 0
    assert sistema.generados == 0
    assert sistema.bitacora == ["repo.lock_administration", "repo.get"]


def test_un_admin_activo_con_otros_roles_puede_crear():
    sistema = Sistema()
    sistema.repositorio.add(usuario(OTRO, "jefe@empresa.com", roles=("SUPERVISOR", "ADMIN")))
    assert sistema.crear(actor_id=OTRO).email == "eva@empresa.com"


def test_un_autor_nulo_o_ajeno_al_repositorio_no_esta_autorizado():
    sistema = Sistema()
    with pytest.raises(errors.NotAuthorized):
        sistema.crear(actor_id=None)
    with pytest.raises(errors.NotAuthorized):
        sistema.crear(actor_id=NADIE)
    sistema.sin_cambios()


# Entradas inválidas y precedencia (PL-1).

ENTRADAS_INVALIDAS = [
    pytest.param({"email": ""}, errors.InvalidEmail, id="correo-vacio"),
    pytest.param({"email": "eva@localhost"}, errors.InvalidEmail, id="correo-una-etiqueta"),
    pytest.param({"email": "análisis@empresa.com"}, errors.InvalidEmail, id="correo-no-ascii"),
    pytest.param({"full_name": ""}, errors.InvalidFullName, id="nombre-vacio"),
    pytest.param({"full_name": " \u00a0 "}, errors.InvalidFullName, id="nombre-nbsp"),
    pytest.param({"full_name": "ñ" * 201}, errors.InvalidFullName, id="nombre-201"),
    pytest.param({"roles": []}, errors.RolesRequired, id="sin-roles"),
    pytest.param({"roles": ["ADMIN", "ADMIN"]}, errors.RepeatedRole, id="rol-repetido"),
    pytest.param({"roles": ["SUPERUSER"]}, errors.InvalidRole, id="SUPERUSER"),
    pytest.param({"roles": ["admin"]}, errors.InvalidRole, id="admin-minusculas"),
    pytest.param({"roles": ["VIEWER", "SUPERUSER"]}, errors.InvalidRole, id="alta-mixta"),
]


@pytest.mark.parametrize(("cambios", "error"), ENTRADAS_INVALIDAS)
def test_las_entradas_invalidas_se_rechazan_sin_escribir_ni_auditar(cambios, error):
    sistema = Sistema()
    with pytest.raises(error):
        sistema.crear(**cambios)
    sistema.sin_cambios()
    assert "repo.add" not in sistema.bitacora
    assert "audit.record" not in sistema.bitacora


def test_el_autor_se_comprueba_antes_que_las_entradas():
    sistema = Sistema()
    with pytest.raises(errors.NotAuthorized):
        sistema.crear(actor_id=NADIE, email="", full_name="", roles=[])
    sistema.sin_cambios()


@pytest.mark.parametrize(
    ("cambios", "error"),
    [
        ({"email": "x", "full_name": "", "roles": []}, errors.InvalidEmail),
        ({"full_name": "", "roles": []}, errors.InvalidFullName),
        ({"roles": ["SUPERUSER", "SUPERUSER"]}, errors.InvalidRole),
    ],
)
def test_entre_las_entradas_manda_el_orden_correo_nombre_roles(cambios, error):
    with pytest.raises(error):
        Sistema().crear(**cambios)


@pytest.mark.parametrize(
    ("cambios", "error"),
    [
        ({"full_name": ""}, errors.InvalidFullName),
        ({"roles": []}, errors.RolesRequired),
        ({"roles": ["SUPERUSER"]}, errors.InvalidRole),
    ],
)
def test_las_entradas_se_comprueban_antes_que_el_duplicado(cambios, error):
    sistema = Sistema()
    with pytest.raises(error):
        sistema.crear(email="luis@empresa.com", **cambios)
    assert "repo.find_by_email" not in sistema.bitacora


# Orden de las llamadas.


def test_el_candado_es_la_primera_llamada_al_repositorio():
    sistema = Sistema()
    sistema.crear()
    assert sistema.bitacora[0] == "repo.lock_administration"


def test_el_orden_completo_de_un_alta():
    sistema = Sistema()
    sistema.crear()
    assert sistema.bitacora == [
        "repo.lock_administration",
        "repo.get",
        "clock.now",
        "id.new",
        "repo.find_by_email",
        "repo.add",
        "audit.record",
    ]


def test_el_candado_se_toma_incluso_cuando_el_autor_se_rechaza():
    sistema = Sistema()
    with pytest.raises(errors.NotAuthorized):
        sistema.crear(actor_id=NADIE)
    assert sistema.bitacora[0] == "repo.lock_administration"


def test_el_reloj_se_lee_una_sola_vez_y_el_instante_es_el_mismo_en_usuario_y_evento():
    sistema = Sistema()
    creado = sistema.crear()
    assert sistema.reloj.lecturas == 1
    [registrado] = sistema.auditoria.events
    assert creado.created_at == registrado.at == AHORA + timedelta(seconds=1)


# Motivo (PL-3).


@pytest.mark.parametrize(
    ("escrito", "guardado"),
    [
        (None, None),
        ("", None),
        ("   ", None),
        (" \t\n ", None),
        ("Alta de personal nuevo", "Alta de personal nuevo"),
        ("  Alta de personal nuevo \n", "Alta de personal nuevo"),
        ("  varias   palabras  ", "varias   palabras"),
    ],
)
def test_el_motivo_se_recorta_y_el_vacio_es_ausencia(escrito, guardado):
    sistema = Sistema()
    sistema.crear(reason=escrito)
    assert sistema.auditoria.events[0].reason == guardado


def test_sin_motivo_se_aplica_igual():
    sistema = Sistema()
    sistema.crear()
    assert sistema.auditoria.events[0].reason is None


@pytest.mark.parametrize("motivo", [5, b"texto", ["texto"], object()])
def test_un_motivo_que_no_es_texto_no_se_convierte_con_str(motivo):
    sistema = Sistema()
    with pytest.raises(TypeError):
        sistema.crear(reason=motivo)
    sistema.sin_cambios()


# Evento de auditoría.


def test_el_alta_emite_un_unico_evento_completo():
    sistema = Sistema()
    creado = sistema.crear(
        email="  Eva@Empresa.com ",
        full_name=" Eva Soto ",
        roles=["VIEWER", "ADMIN", "SUPERVISOR"],
        reason=" Alta ",
    )
    assert len(sistema.auditoria.events) == 1
    [registrado] = sistema.auditoria.events
    assert registrado.actor_id == ANA
    assert registrado.at == creado.created_at
    assert registrado.action is AuditAction.USER_CREATED
    assert registrado.entity == "app_user"
    assert registrado.entity_id == creado.id
    assert registrado.old_value is None
    assert registrado.new_value == {
        "email": "eva@empresa.com",
        "full_name": "Eva Soto",
        "active": True,
        "roles": ("ADMIN", "SUPERVISOR", "VIEWER"),
    }
    assert registrado.reason == "Alta"


class AuditoriaQueMiraElRepositorio:
    """Anota si el usuario ya estaba escrito cuando llegó el evento."""

    def __init__(self, repositorio):
        self._repositorio = repositorio
        self.events = []
        self.usuario_escrito = None

    def record(self, event):
        self.usuario_escrito = self._repositorio.get(event.entity_id) is not None
        self.events.append(event)


def test_el_evento_llega_despues_de_escribir_el_usuario():
    repositorio = InMemoryUserRepository()
    repositorio.add(usuario(ANA, roles=("ADMIN",)))
    auditoria = AuditoriaQueMiraElRepositorio(repositorio)
    servicio = UserAdministration(repositorio, auditoria, FixedClock(AHORA), lambda: LUIS)
    servicio.create_user(ANA, "eva@empresa.com", "Eva Soto", ["VIEWER"])
    assert auditoria.usuario_escrito is True


# Fallo de la auditoría.


def test_si_la_auditoria_falla_la_excepcion_llega_sin_cambios_ni_captura():
    class AuditoriaQueFalla:
        error = AuditFailure("auditoría caída")

        def record(self, event):
            raise self.error

    sistema = Sistema(auditoria=AuditoriaQueFalla())
    with pytest.raises(AuditFailure) as exc:
        sistema.crear()
    assert exc.value is AuditoriaQueFalla.error
    # El doble en memoria no tiene transacciones: aquí no se afirma nada sobre
    # revertir el cambio. Eso se comprueba con PostgreSQL.
    assert sistema.bitacora[-1] == "audit.record"
    assert sistema.bitacora.count("audit.record") == 1


def test_con_el_doble_que_falla_del_contrato_tambien_se_propaga():
    sistema = Sistema(auditoria=FailingAudit())
    with pytest.raises(AuditFailure):
        sistema.crear()


# Desactivación.

def desactivar(sistema, usuario_id=LUIS, **cambios):
    datos = {"actor_id": ANA, "user_id": usuario_id}
    return sistema.servicio.deactivate_user(**(datos | cambios))


def sistema_con(*usuarios, auditoria=None):
    sistema = Sistema(auditoria=auditoria)
    for nuevo in usuarios:
        sistema.repositorio.add(nuevo)
    return sistema


def segundo_admin(estado=None):
    admin = usuario(OTRO, "otro@empresa.com", roles=("ADMIN",))
    return admin.deactivated(AHORA) if estado == "desactivado" else admin


def sin_desactivar(sistema, usuario_id, antes):
    assert sistema.repositorio.get(usuario_id) == antes
    assert sistema.auditoria.events == []
    assert "repo.mark_deactivated" not in sistema.bitacora
    assert "audit.record" not in sistema.bitacora


def test_desactivar_fija_la_fecha_y_conserva_el_resto():
    sistema = Sistema()
    antes = sistema.repositorio.get(LUIS)

    resultado = desactivar(sistema)

    assert not resultado.active
    assert resultado.deactivated_at == AHORA + timedelta(seconds=1)
    assert resultado.email == antes.email
    assert resultado.full_name == antes.full_name
    assert resultado.roles == antes.roles
    assert resultado.created_at == antes.created_at
    assert sistema.repositorio.get(LUIS) == resultado


def test_desactivar_no_toca_a_los_demas_usuarios():
    sistema = Sistema()
    ana = sistema.repositorio.get(ANA)
    desactivar(sistema)
    assert sistema.repositorio.get(ANA) == ana


def test_un_usuario_inexistente_se_rechaza():
    sistema = Sistema()
    with pytest.raises(errors.UserNotFound):
        desactivar(sistema, NADIE)
    assert sistema.repositorio.get(NADIE) is None
    assert sistema.auditoria.events == []
    assert "repo.mark_deactivated" not in sistema.bitacora


def test_un_usuario_ya_desactivado_se_rechaza_y_conserva_su_fecha():
    sistema = Sistema()
    sistema.repositorio.mark_deactivated(LUIS, AHORA)
    antes = sistema.repositorio.get(LUIS)
    with pytest.raises(errors.AlreadyDeactivated):
        desactivar(sistema)
    sin_desactivar(sistema, LUIS, antes)
    assert antes.deactivated_at == AHORA


def test_el_unico_admin_activo_no_se_puede_desactivar_ni_a_si_mismo():
    sistema = Sistema()
    antes = sistema.repositorio.get(ANA)
    with pytest.raises(errors.LastActiveAdmin):
        desactivar(sistema, ANA)
    sin_desactivar(sistema, ANA, antes)
    assert sistema.repositorio.count_active_admins() == 1


def test_los_admin_desactivados_no_cuentan_para_la_proteccion():
    sistema = sistema_con(segundo_admin("desactivado"))
    antes = sistema.repositorio.get(ANA)
    with pytest.raises(errors.LastActiveAdmin):
        desactivar(sistema, ANA)
    sin_desactivar(sistema, ANA, antes)


def test_un_admin_con_otros_roles_cuenta_como_admin():
    sistema = Sistema()
    sistema.repositorio.add_role(ANA, Role.SUPERVISOR)
    antes = sistema.repositorio.get(ANA)
    with pytest.raises(errors.LastActiveAdmin):
        desactivar(sistema, ANA)
    sin_desactivar(sistema, ANA, antes)


def test_con_dos_admin_activos_se_puede_desactivar_a_otro_admin():
    sistema = sistema_con(segundo_admin())
    resultado = desactivar(sistema, OTRO)
    assert not resultado.active
    assert sistema.repositorio.count_active_admins() == 1
    assert sistema.repositorio.get(ANA).active


def test_con_dos_admin_activos_el_autor_puede_desactivarse_a_si_mismo():
    sistema = sistema_con(segundo_admin())
    resultado = desactivar(sistema, ANA)
    assert not resultado.active
    assert sistema.repositorio.count_active_admins() == 1
    assert sistema.auditoria.events[0].actor_id == ANA
    assert sistema.auditoria.events[0].entity_id == ANA


@pytest.mark.parametrize("rol", [r for r in Role if r is not Role.ADMIN])
def test_un_no_admin_se_puede_desactivar_aunque_solo_quede_un_admin(rol):
    sistema = sistema_con(usuario(OTRO, "otro@empresa.com", roles=(rol.value,)))
    assert sistema.repositorio.count_active_admins() == 1
    assert not desactivar(sistema, OTRO).active
    assert sistema.repositorio.count_active_admins() == 1
    assert "repo.count_active_admins" not in sistema.bitacora


@pytest.mark.parametrize("autor", _autores())
def test_desactivar_con_un_autor_no_autorizado_no_escribe_ni_audita(autor):
    sistema = Sistema()
    if autor is not None:
        sistema.repositorio.add(autor)
    antes = sistema.repositorio.get(LUIS)

    with pytest.raises(errors.NotAuthorized) as exc:
        desactivar(sistema, LUIS, actor_id=OTRO)

    assert str(exc.value) == errors.NotAuthorized.message
    sin_desactivar(sistema, LUIS, antes)
    assert sistema.reloj.lecturas == 0
    assert sistema.bitacora == ["repo.lock_administration", "repo.get"]


def test_un_admin_activo_con_otros_roles_puede_desactivar():
    sistema = sistema_con(usuario(OTRO, "jefe@empresa.com", roles=("SUPERVISOR", "ADMIN")))
    assert not desactivar(sistema, LUIS, actor_id=OTRO).active


def test_el_autor_se_comprueba_antes_que_el_destino():
    sistema = Sistema()
    with pytest.raises(errors.NotAuthorized):
        desactivar(sistema, NADIE, actor_id=OTRO)
    assert sistema.reloj.lecturas == 0


def test_un_destino_inexistente_precede_a_un_motivo_valido_y_a_la_proteccion():
    sistema = Sistema()
    with pytest.raises(errors.UserNotFound):
        desactivar(sistema, NADIE, reason="  motivo  ")


def test_ya_desactivado_precede_al_ultimo_admin():
    sistema = sistema_con(segundo_admin("desactivado"))
    with pytest.raises(errors.AlreadyDeactivated):
        desactivar(sistema, OTRO)
    assert sistema.repositorio.count_active_admins() == 1


def test_el_orden_de_llamadas_de_un_no_admin():
    sistema = Sistema()
    desactivar(sistema)
    assert sistema.bitacora == [
        "repo.lock_administration",
        "repo.get",
        "clock.now",
        "repo.get",
        "repo.mark_deactivated",
        "audit.record",
    ]


def test_el_orden_de_llamadas_de_un_admin():
    sistema = sistema_con(segundo_admin())
    desactivar(sistema, OTRO)
    assert sistema.bitacora == [
        "repo.lock_administration",
        "repo.get",
        "clock.now",
        "repo.get",
        "repo.count_active_admins",
        "repo.mark_deactivated",
        "audit.record",
    ]


def test_el_reloj_se_lee_una_vez_y_el_mismo_instante_va_al_usuario_y_al_evento():
    sistema = Sistema()
    resultado = desactivar(sistema)
    assert sistema.reloj.lecturas == 1
    assert sistema.auditoria.events[0].at == resultado.deactivated_at


def test_se_emite_un_solo_evento_completo_con_valores_anterior_y_nuevo():
    sistema = Sistema()
    desactivar(sistema, reason="Baja de la empresa")
    assert len(sistema.auditoria.events) == 1
    ev = sistema.auditoria.events[0]
    assert ev.actor_id == ANA
    assert ev.at == AHORA + timedelta(seconds=1)
    assert ev.action is AuditAction.USER_DEACTIVATED
    assert ev.entity == "app_user"
    assert ev.entity_id == LUIS
    assert dict(ev.old_value) == {"active": True}
    assert dict(ev.new_value) == {"active": False}
    assert ev.reason == "Baja de la empresa"


def test_el_evento_se_entrega_despues_de_escribir():
    vistos = []

    class Observador:
        def record(self, event):
            vistos.append(sistema.repositorio.get(event.entity_id))

    sistema = Sistema(auditoria=Observador())
    desactivar(sistema)
    assert [u.active for u in vistos] == [False]


@pytest.mark.parametrize(
    ("motivo", "esperado"),
    [
        (None, None),
        ("", None),
        ("   \t\n ", None),
        ("  Baja  ", "Baja"),
        ("Baja\ninterna", "Baja\ninterna"),
        ("x" * 5000, "x" * 5000),
    ],
)
def test_el_motivo_es_opcional_recortado_y_el_vacio_es_ausencia(motivo, esperado):
    sistema = Sistema()
    assert not desactivar(sistema, reason=motivo).active
    assert sistema.auditoria.events[0].reason == esperado


def test_sin_motivo_la_desactivacion_se_aplica():
    sistema = Sistema()
    assert not sistema.servicio.deactivate_user(ANA, LUIS).active
    assert sistema.auditoria.events[0].reason is None


@pytest.mark.parametrize("motivo", [5, b"x", ["x"], object()])
def test_un_motivo_que_no_es_texto_no_se_convierte_ni_escribe(motivo):
    sistema = Sistema()
    antes = sistema.repositorio.get(LUIS)
    with pytest.raises(TypeError):
        desactivar(sistema, reason=motivo)
    sin_desactivar(sistema, LUIS, antes)


def test_si_la_auditoria_falla_la_misma_excepcion_llega_sin_captura():
    class AuditoriaQueFalla:
        error = AuditFailure("auditoría caída")

        def record(self, event):
            raise self.error

    sistema = Sistema(auditoria=AuditoriaQueFalla())
    with pytest.raises(AuditFailure) as exc:
        desactivar(sistema)
    assert exc.value is AuditoriaQueFalla.error
    # El doble en memoria no tiene transacciones: no se afirma nada sobre
    # revertir el cambio. Eso se comprueba con PostgreSQL.
    assert sistema.bitacora[-1] == "audit.record"
    assert sistema.bitacora.count("audit.record") == 1


def test_desactivar_con_el_doble_que_falla_del_contrato_tambien_propaga():
    with pytest.raises(AuditFailure):
        desactivar(Sistema(auditoria=FailingAudit()))


def test_el_alta_sigue_comportandose_igual_junto_a_la_desactivacion():
    sistema = Sistema()
    creado = sistema.crear()
    assert sistema.bitacora == [
        "repo.lock_administration",
        "repo.get",
        "clock.now",
        "id.new",
        "repo.find_by_email",
        "repo.add",
        "audit.record",
    ]
    assert creado.active
    assert sistema.auditoria.events[0].action is AuditAction.USER_CREATED
    assert not desactivar(sistema, creado.id).active
    assert [e.action for e in sistema.auditoria.events] == [
        AuditAction.USER_CREATED,
        AuditAction.USER_DEACTIVATED,
    ]


def test_el_caso_de_uso_no_confirma_ni_revierte():
    assert not {"commit", "rollback"} & set(dir(UserAdministration))


# Asignar y retirar roles.

ROSA = UUID("00000000-0000-0000-0000-000000000005")


def asignar(sistema, rol, usuario_id=LUIS, **cambios):
    datos = {"actor_id": ANA, "user_id": usuario_id, "role": rol}
    return sistema.servicio.assign_role(**(datos | cambios))


def retirar(sistema, rol, usuario_id=LUIS, **cambios):
    datos = {"actor_id": ANA, "user_id": usuario_id, "role": rol}
    return sistema.servicio.remove_role(**(datos | cambios))


def con_rosa(*usuarios, auditoria=None):
    """Sistema con Rosa (SUPERVISOR y VIEWER), a quien se le pueden retirar roles."""
    return sistema_con(
        usuario(ROSA, "rosa@empresa.com", roles=("SUPERVISOR", "VIEWER")),
        *usuarios,
        auditoria=auditoria,
    )


def sin_cambio_de_roles(sistema, usuario_id, antes):
    assert sistema.repositorio.get(usuario_id) == antes
    assert sistema.auditoria.events == []
    assert "repo.add_role" not in sistema.bitacora
    assert "repo.remove_role" not in sistema.bitacora
    assert "audit.record" not in sistema.bitacora


def test_asignar_agrega_el_rol_y_conserva_los_demas_roles_y_campos():
    sistema = Sistema()
    antes = sistema.repositorio.get(LUIS)

    resultado = asignar(sistema, "SUPERVISOR")

    assert resultado.roles == {Role.VIEWER, Role.SUPERVISOR}
    assert resultado.email == antes.email
    assert resultado.full_name == antes.full_name
    assert resultado.created_at == antes.created_at
    assert resultado.deactivated_at is None
    assert resultado.active
    assert sistema.repositorio.get(LUIS) == resultado


def test_asignar_admin_es_posible():
    sistema = Sistema()
    assert Role.ADMIN in asignar(sistema, "ADMIN").roles
    assert sistema.repositorio.count_active_admins() == 2


@pytest.mark.parametrize("rol", ["SUPERUSER", "admin", "Admin", " ADMIN", "ADMIN ", "", 5, None])
def test_asignar_convierte_el_rol_de_forma_estricta(rol):
    sistema = Sistema()
    antes = sistema.repositorio.get(LUIS)
    with pytest.raises(errors.InvalidRole):
        asignar(sistema, rol)
    sin_cambio_de_roles(sistema, LUIS, antes)


@pytest.mark.parametrize("rol", ["SUPERUSER", "admin", "ADMIN ", ""])
def test_retirar_convierte_el_rol_de_forma_estricta(rol):
    sistema = con_rosa()
    antes = sistema.repositorio.get(ROSA)
    with pytest.raises(errors.InvalidRole):
        retirar(sistema, rol, ROSA)
    sin_cambio_de_roles(sistema, ROSA, antes)


@pytest.mark.parametrize("operacion", [asignar, retirar])
def test_un_usuario_inexistente_se_rechaza_al_cambiar_roles(operacion):
    sistema = Sistema()
    with pytest.raises(errors.UserNotFound):
        operacion(sistema, "VIEWER", NADIE)
    assert sistema.auditoria.events == []
    assert "repo.add_role" not in sistema.bitacora
    assert "repo.remove_role" not in sistema.bitacora


@pytest.mark.parametrize("operacion", [asignar, retirar])
def test_un_usuario_desactivado_se_rechaza_al_cambiar_roles(operacion):
    sistema = con_rosa()
    sistema.repositorio.mark_deactivated(ROSA, AHORA)
    antes = sistema.repositorio.get(ROSA)
    with pytest.raises(errors.UserDeactivated):
        operacion(sistema, "VIEWER", ROSA)
    sin_cambio_de_roles(sistema, ROSA, antes)


def test_asignar_un_rol_ya_asignado_se_rechaza():
    sistema = Sistema()
    antes = sistema.repositorio.get(LUIS)
    with pytest.raises(errors.RoleAlreadyAssigned):
        asignar(sistema, "VIEWER")
    sin_cambio_de_roles(sistema, LUIS, antes)


def test_retirar_quita_el_rol_y_conserva_los_demas_roles_y_campos():
    sistema = con_rosa()
    antes = sistema.repositorio.get(ROSA)

    resultado = retirar(sistema, "VIEWER", ROSA)

    assert resultado.roles == {Role.SUPERVISOR}
    assert resultado.email == antes.email
    assert resultado.full_name == antes.full_name
    assert resultado.created_at == antes.created_at
    assert resultado.active
    assert sistema.repositorio.get(ROSA) == resultado
    # El usuario permanece: retirar un rol no lo borra (D-8).
    assert sistema.repositorio.get(ROSA) is not None


def test_retirar_un_rol_no_asignado_se_rechaza():
    sistema = Sistema()
    antes = sistema.repositorio.get(LUIS)
    with pytest.raises(errors.RoleNotAssigned):
        retirar(sistema, "SUPERVISOR")
    sin_cambio_de_roles(sistema, LUIS, antes)


def test_retirar_el_ultimo_rol_se_rechaza():
    sistema = Sistema()
    antes = sistema.repositorio.get(LUIS)
    with pytest.raises(errors.LastRole):
        retirar(sistema, "VIEWER")
    sin_cambio_de_roles(sistema, LUIS, antes)


def test_retirar_admin_al_unico_admin_activo_se_rechaza():
    sistema = sistema_con()
    sistema.repositorio.add_role(ANA, Role.SUPERVISOR)
    antes = sistema.repositorio.get(ANA)
    with pytest.raises(errors.LastActiveAdmin):
        retirar(sistema, "ADMIN", ANA)
    sin_cambio_de_roles(sistema, ANA, antes)


def test_retirar_admin_a_si_mismo_con_otro_admin_activo_es_posible():
    sistema = sistema_con(segundo_admin())
    sistema.repositorio.add_role(ANA, Role.SUPERVISOR)
    resultado = retirar(sistema, "ADMIN", ANA)
    assert resultado.roles == {Role.SUPERVISOR}
    assert sistema.repositorio.count_active_admins() == 1
    assert sistema.auditoria.events[0].actor_id == ANA


def test_retirar_admin_a_otro_con_dos_admin_activos_es_posible():
    sistema = sistema_con(usuario(OTRO, "otro@empresa.com", roles=("ADMIN", "VIEWER")))
    resultado = retirar(sistema, "ADMIN", OTRO)
    assert resultado.roles == {Role.VIEWER}
    assert sistema.repositorio.get(ANA).is_administrator


def test_un_admin_desactivado_no_cuenta_para_retirar_admin():
    desactivado = usuario(OTRO, "otro@empresa.com", roles=("ADMIN",)).deactivated(AHORA)
    sistema = sistema_con(desactivado)
    sistema.repositorio.add_role(ANA, Role.SUPERVISOR)
    antes = sistema.repositorio.get(ANA)
    with pytest.raises(errors.LastActiveAdmin):
        retirar(sistema, "ADMIN", ANA)
    sin_cambio_de_roles(sistema, ANA, antes)


def test_retirar_otro_rol_al_unico_admin_es_posible_sin_consultar_el_recuento():
    sistema = sistema_con()
    sistema.repositorio.add_role(ANA, Role.SUPERVISOR)
    assert retirar(sistema, "SUPERVISOR", ANA).roles == {Role.ADMIN}
    assert "repo.count_active_admins" not in sistema.bitacora


# Precedencia entre errores (PL-1) al cambiar roles.


def test_autor_rol_y_destino_se_comprueban_en_ese_orden():
    sistema = Sistema()
    with pytest.raises(errors.NotAuthorized):
        asignar(sistema, "SUPERUSER", NADIE, actor_id=OTRO)
    with pytest.raises(errors.InvalidRole):
        asignar(sistema, "SUPERUSER", NADIE)
    with pytest.raises(errors.InvalidRole):
        retirar(sistema, "SUPERUSER", NADIE)
    with pytest.raises(errors.UserNotFound):
        asignar(sistema, "VIEWER", NADIE)


def test_desactivado_precede_a_repetido_y_a_no_asignado():
    sistema = Sistema()
    sistema.repositorio.mark_deactivated(LUIS, AHORA)
    with pytest.raises(errors.UserDeactivated):
        asignar(sistema, "VIEWER")  # ya asignado
    with pytest.raises(errors.UserDeactivated):
        retirar(sistema, "ADMIN")  # no asignado
    with pytest.raises(errors.UserDeactivated):
        retirar(sistema, "VIEWER")  # último rol


def test_no_asignado_precede_a_ultimo_rol():
    sistema = Sistema()
    with pytest.raises(errors.RoleNotAssigned):
        retirar(sistema, "ADMIN", LUIS)


def test_ultimo_rol_precede_a_ultimo_admin_cuando_coinciden():
    # Ana es la única ADMIN activa y ADMIN es su único rol: coinciden las dos reglas.
    sistema = Sistema()
    antes = sistema.repositorio.get(ANA)
    with pytest.raises(errors.LastRole):
        retirar(sistema, "ADMIN", ANA)
    sin_cambio_de_roles(sistema, ANA, antes)
    assert "repo.count_active_admins" not in sistema.bitacora


def test_el_ultimo_admin_solo_se_comprueba_si_no_es_el_ultimo_rol():
    sistema = Sistema()
    sistema.repositorio.add_role(ANA, Role.VIEWER)
    with pytest.raises(errors.LastActiveAdmin):
        retirar(sistema, "ADMIN", ANA)


# Orden de llamadas, instante y evento al cambiar roles.


def test_el_orden_de_llamadas_al_asignar():
    sistema = Sistema()
    asignar(sistema, "SUPERVISOR")
    assert sistema.bitacora == [
        "repo.lock_administration",
        "repo.get",
        "clock.now",
        "repo.get",
        "repo.add_role",
        "audit.record",
    ]


def test_el_orden_de_llamadas_al_retirar_un_rol_que_no_es_admin():
    sistema = con_rosa()
    retirar(sistema, "VIEWER", ROSA)
    assert sistema.bitacora == [
        "repo.lock_administration",
        "repo.get",
        "clock.now",
        "repo.get",
        "repo.remove_role",
        "audit.record",
    ]


def test_el_orden_de_llamadas_al_retirar_admin():
    sistema = sistema_con(usuario(OTRO, "otro@empresa.com", roles=("ADMIN", "VIEWER")))
    retirar(sistema, "ADMIN", OTRO)
    assert sistema.bitacora == [
        "repo.lock_administration",
        "repo.get",
        "clock.now",
        "repo.get",
        "repo.count_active_admins",
        "repo.remove_role",
        "audit.record",
    ]


def test_asignar_emite_un_evento_con_los_roles_antes_y_despues_ordenados():
    sistema = Sistema()
    asignar(sistema, "ADMIN", reason="  Ascenso ")
    assert len(sistema.auditoria.events) == 1
    ev = sistema.auditoria.events[0]
    assert ev.actor_id == ANA
    assert ev.at == AHORA + timedelta(seconds=1)
    assert ev.action is AuditAction.ROLE_ASSIGNED
    assert ev.entity == "user_role"
    assert ev.entity_id == LUIS
    assert dict(ev.old_value) == {"roles": ("VIEWER",)}
    assert dict(ev.new_value) == {"roles": ("ADMIN", "VIEWER")}
    assert ev.reason == "Ascenso"
    assert sistema.reloj.lecturas == 1


def test_retirar_emite_un_evento_con_los_roles_antes_y_despues_ordenados():
    sistema = sistema_con(
        usuario(OTRO, "otro@empresa.com", roles=("VIEWER", "ADMIN", "SUPERVISOR"))
    )
    retirar(sistema, "ADMIN", OTRO)
    assert len(sistema.auditoria.events) == 1
    ev = sistema.auditoria.events[0]
    assert ev.action is AuditAction.ROLE_REMOVED
    assert ev.entity == "user_role"
    assert ev.entity_id == OTRO
    assert ev.at == AHORA + timedelta(seconds=1)
    assert dict(ev.old_value) == {"roles": ("ADMIN", "SUPERVISOR", "VIEWER")}
    assert dict(ev.new_value) == {"roles": ("SUPERVISOR", "VIEWER")}
    assert ev.reason is None


@pytest.mark.parametrize("operacion", ["asignar", "retirar"])
def test_el_evento_de_roles_se_entrega_despues_de_escribir(operacion):
    vistos = []

    class Observador:
        def record(self, event):
            vistos.append(sistema.repositorio.get(event.entity_id).roles)

    sistema = con_rosa(auditoria=Observador())
    if operacion == "asignar":
        asignar(sistema, "ADMIN", ROSA)
        assert vistos == [{Role.SUPERVISOR, Role.VIEWER, Role.ADMIN}]
    else:
        retirar(sistema, "VIEWER", ROSA)
        assert vistos == [{Role.SUPERVISOR}]


@pytest.mark.parametrize("operacion", ["asignar", "retirar"])
@pytest.mark.parametrize(
    ("motivo", "esperado"),
    [(None, None), ("", None), ("  \t\n", None), ("  Cambio  ", "Cambio")],
)
def test_el_motivo_de_roles_es_opcional_recortado_y_el_vacio_es_ausencia(
    operacion, motivo, esperado
):
    sistema = con_rosa()
    if operacion == "asignar":
        asignar(sistema, "ADMIN", ROSA, reason=motivo)
    else:
        retirar(sistema, "VIEWER", ROSA, reason=motivo)
    assert sistema.auditoria.events[0].reason == esperado


@pytest.mark.parametrize("operacion", [asignar, retirar])
@pytest.mark.parametrize("motivo", [5, b"x", ["x"]])
def test_un_motivo_que_no_es_texto_no_se_convierte_ni_escribe_al_cambiar_roles(
    operacion, motivo
):
    sistema = con_rosa()
    antes = sistema.repositorio.get(ROSA)
    with pytest.raises(TypeError):
        operacion(sistema, "VIEWER", ROSA, reason=motivo)
    sin_cambio_de_roles(sistema, ROSA, antes)


# Consolidado de los cuatro métodos.


def _alta(s, actor):
    return s.servicio.create_user(actor, "eva@empresa.com", "Eva Soto", ["VIEWER"])


def _baja(s, actor):
    return s.servicio.deactivate_user(actor, LUIS)


def _asigna(s, actor):
    return s.servicio.assign_role(actor, LUIS, "SUPERVISOR")


def _retira(s, actor):
    return s.servicio.remove_role(actor, ROSA, "VIEWER")


CUATRO_OPERACIONES = [
    pytest.param(_alta, id="create_user"),
    pytest.param(_baja, id="deactivate_user"),
    pytest.param(_asigna, id="assign_role"),
    pytest.param(_retira, id="remove_role"),
]

ESCRITURAS = {
    "repo.add",
    "repo.mark_deactivated",
    "repo.add_role",
    "repo.remove_role",
    "audit.record",
}


def _estado(sistema):
    ids = [ANA, LUIS, ROSA, OTRO, UUID(int=1001)]
    return [sistema.repositorio.get(i) for i in ids]


@pytest.mark.parametrize("operacion", CUATRO_OPERACIONES)
@pytest.mark.parametrize("autor", _autores())
def test_los_cuatro_metodos_rechazan_a_autores_no_autorizados_sin_escribir(operacion, autor):
    sistema = con_rosa()
    if autor is not None:
        sistema.repositorio.add(autor)
    antes = _estado(sistema)

    with pytest.raises(errors.NotAuthorized) as exc:
        operacion(sistema, OTRO)

    assert str(exc.value) == errors.NotAuthorized.message
    assert _estado(sistema) == antes
    assert sistema.auditoria.events == []
    assert sistema.bitacora == ["repo.lock_administration", "repo.get"]
    assert sistema.reloj.lecturas == 0


@pytest.mark.parametrize("operacion", CUATRO_OPERACIONES)
def test_los_cuatro_metodos_admiten_a_un_admin_activo_con_otros_roles(operacion):
    sistema = con_rosa(usuario(OTRO, "jefe@empresa.com", roles=("SUPERVISOR", "ADMIN")))
    operacion(sistema, OTRO)
    assert len(sistema.auditoria.events) == 1
    assert sistema.auditoria.events[0].actor_id == OTRO


def _rechazo(nombre, error, preparar=None):
    return pytest.param(nombre, error, preparar, id=f"{nombre}-{error.__name__}")


def _desactivar():
    def preparar(s):
        s.repositorio.mark_deactivated(ROSA, AHORA)

    return preparar


def _solo_admin_con_otro_rol(s):
    s.repositorio.add_role(ANA, Role.VIEWER)


def _ya_desactivado(s):
    s.repositorio.mark_deactivated(LUIS, AHORA)


RECHAZOS = [
    _rechazo("alta", errors.EmailAlreadyRegistered, lambda s: None),
    _rechazo("alta_correo", errors.InvalidEmail),
    _rechazo("alta_nombre", errors.InvalidFullName),
    _rechazo("alta_rol", errors.InvalidRole),
    _rechazo("alta_sin_roles", errors.RolesRequired),
    _rechazo("alta_repetidos", errors.RepeatedRole),
    _rechazo("baja_inexistente", errors.UserNotFound),
    _rechazo("baja_repetida", errors.AlreadyDeactivated, _ya_desactivado),
    _rechazo("baja_ultimo_admin", errors.LastActiveAdmin),
    _rechazo("asignar_rol", errors.InvalidRole),
    _rechazo("asignar_inexistente", errors.UserNotFound),
    _rechazo("asignar_desactivado", errors.UserDeactivated, _desactivar()),
    _rechazo("asignar_repetido", errors.RoleAlreadyAssigned),
    _rechazo("retirar_rol", errors.InvalidRole),
    _rechazo("retirar_inexistente", errors.UserNotFound),
    _rechazo("retirar_desactivado", errors.UserDeactivated, _desactivar()),
    _rechazo("retirar_no_asignado", errors.RoleNotAssigned),
    _rechazo("retirar_ultimo_rol", errors.LastRole),
    _rechazo("retirar_ultimo_admin", errors.LastActiveAdmin, _solo_admin_con_otro_rol),
]

_LLAMADAS = {
    "alta": lambda s: s.servicio.create_user(ANA, "luis@empresa.com", "Eva Soto", ["VIEWER"]),
    "alta_correo": lambda s: s.servicio.create_user(ANA, "sin-arroba", "Eva Soto", ["VIEWER"]),
    "alta_nombre": lambda s: s.servicio.create_user(ANA, "eva@empresa.com", "  ", ["VIEWER"]),
    "alta_rol": lambda s: s.servicio.create_user(ANA, "eva@empresa.com", "Eva", ["VIEWER", "X"]),
    "alta_sin_roles": lambda s: s.servicio.create_user(ANA, "eva@empresa.com", "Eva", []),
    "alta_repetidos": lambda s: s.servicio.create_user(
        ANA, "eva@empresa.com", "Eva", ["VIEWER", "VIEWER"]
    ),
    "baja_inexistente": lambda s: s.servicio.deactivate_user(ANA, NADIE),
    "baja_repetida": lambda s: s.servicio.deactivate_user(ANA, LUIS),
    "baja_ultimo_admin": lambda s: s.servicio.deactivate_user(ANA, ANA),
    "asignar_rol": lambda s: s.servicio.assign_role(ANA, LUIS, "SUPERUSER"),
    "asignar_inexistente": lambda s: s.servicio.assign_role(ANA, NADIE, "VIEWER"),
    "asignar_desactivado": lambda s: s.servicio.assign_role(ANA, ROSA, "ADMIN"),
    "asignar_repetido": lambda s: s.servicio.assign_role(ANA, LUIS, "VIEWER"),
    "retirar_rol": lambda s: s.servicio.remove_role(ANA, ROSA, "SUPERUSER"),
    "retirar_inexistente": lambda s: s.servicio.remove_role(ANA, NADIE, "VIEWER"),
    "retirar_desactivado": lambda s: s.servicio.remove_role(ANA, ROSA, "VIEWER"),
    "retirar_no_asignado": lambda s: s.servicio.remove_role(ANA, LUIS, "SUPERVISOR"),
    "retirar_ultimo_rol": lambda s: s.servicio.remove_role(ANA, LUIS, "VIEWER"),
    "retirar_ultimo_admin": lambda s: s.servicio.remove_role(ANA, ANA, "ADMIN"),
}


@pytest.mark.parametrize(("nombre", "error", "preparar"), RECHAZOS)
def test_cada_rechazo_de_negocio_no_escribe_ni_audita(nombre, error, preparar):
    sistema = con_rosa()
    if preparar is not None:
        preparar(sistema)
    antes = _estado(sistema)

    with pytest.raises(error):
        _LLAMADAS[nombre](sistema)

    assert _estado(sistema) == antes
    assert sistema.auditoria.events == []
    assert not ESCRITURAS & set(sistema.bitacora)


def test_cada_tipo_de_error_de_negocio_de_los_casos_de_uso_tiene_un_rechazo_probado():
    probados = {error for _, error, _ in (p.values for p in RECHAZOS)}
    esperados = {
        errors.EmailAlreadyRegistered,
        errors.InvalidEmail,
        errors.InvalidFullName,
        errors.InvalidRole,
        errors.RolesRequired,
        errors.RepeatedRole,
        errors.UserNotFound,
        errors.AlreadyDeactivated,
        errors.LastActiveAdmin,
        errors.UserDeactivated,
        errors.RoleAlreadyAssigned,
        errors.RoleNotAssigned,
        errors.LastRole,
    }
    assert probados == esperados


@pytest.mark.parametrize("operacion", CUATRO_OPERACIONES)
def test_los_cuatro_metodos_propagan_el_mismo_fallo_de_auditoria_sin_capturarlo(operacion):
    class AuditoriaQueFalla:
        error = AuditFailure("auditoría caída")

        def record(self, event):
            raise self.error

    sistema = con_rosa(auditoria=AuditoriaQueFalla())
    with pytest.raises(AuditFailure) as exc:
        operacion(sistema, ANA)
    assert exc.value is AuditoriaQueFalla.error
    # El doble en memoria no tiene transacciones: no se afirma nada sobre
    # revertir el cambio. Eso se comprueba con PostgreSQL.
    assert sistema.bitacora[-1] == "audit.record"
    assert sistema.bitacora.count("audit.record") == 1


@pytest.mark.parametrize("operacion", CUATRO_OPERACIONES)
def test_los_cuatro_metodos_propagan_el_doble_que_falla_del_contrato(operacion):
    with pytest.raises(AuditFailure):
        operacion(con_rosa(auditoria=FailingAudit()), ANA)


def test_ninguna_prueba_sustituye_en_silencio_a_otra():
    for ruta in sorted((Path(__file__).parent).glob("test_*.py")):
        arbol = ast.parse(ruta.read_text(encoding="utf-8"))
        nombres = [n.name for n in arbol.body if isinstance(n, ast.FunctionDef)]
        repetidos = sorted({n for n in nombres if nombres.count(n) > 1})
        assert not repetidos, (ruta.name, repetidos)


# Dependencias.


def test_el_caso_de_uso_no_importa_infraestructura():
    raiz = Path(__file__).resolve().parents[2] / "app" / "modules" / "auth"
    prohibidos = ("sqlalchemy", "fastapi", "psycopg", "app.config", "app.main")
    for ruta in (raiz / "application").glob("*.py"):
        for nodo in ast.walk(ast.parse(ruta.read_text(encoding="utf-8"))):
            if isinstance(nodo, ast.Import):
                nombres = [alias.name for alias in nodo.names]
            elif isinstance(nodo, ast.ImportFrom):
                nombres = [nodo.module or ""]
            else:
                continue
            for nombre in nombres:
                assert not nombre.startswith(prohibidos), (ruta.name, nombre)
