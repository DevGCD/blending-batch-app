"""Altas simultáneas y unicidad del correo con PostgreSQL.

Solo sobre una base temporal propia, migrada. Cada hilo usa su propia sesión (y por tanto su
propia conexión del pool); ninguna ``Session`` se comparte. Reglas de terminación del plan:

- toda espera de Python tiene plazo y un tiempo agotado es un fallo con mensaje, nunca una prueba
  aprobada; además, toda transacción (de hilos y de observadores) empieza con ``lock_timeout`` y
  ``statement_timeout`` menores que ese plazo, de modo que la base también corta lo que dure más;
- las auditorías retenidas y las barreras se liberan o abortan en el ``__exit__`` de ``Escenario``;
- cada hilo recoge su excepción y el hilo principal la comprueba, también si la prueba ya falló;
- la terminación de todos los hilos se comprueba siempre; si alguno sigue vivo, el proceso se
  detiene (``_abortar``) y no se continúa con la limpieza ni con otra prueba;
- el candado se observa por PID: se identifica qué sesión lo tiene y cuál espera, y se comprueba
  que no queda ninguno retenido;
- el resultado se lee desde una conexión independiente, ya terminadas las transacciones.

El orden entre hilos se fija con eventos, una barrera (solo donde ningún hilo puede estar
bloqueado por el candado) y la lectura de ``pg_locks``; no con pausas arbitrarias. Las pruebas del
fallo de auditoría no están aquí.

Segunda parte, al final del módulo: el último ADMIN activo ante dos operaciones
simultáneas que lo reducen. Reutiliza las ayudas anteriores sin cambiar las de la primera parte.
"""

import os
import threading
from collections.abc import Callable
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text

from app.modules.auth.adapters.postgres_user_repository import (
    ADMINISTRATION_LOCK_KEY,
    PostgresUserRepository,
)
from app.modules.auth.application.user_administration import UserAdministration
from app.modules.auth.domain import errors
from app.modules.auth.domain.roles import Role
from app.modules.auth.domain.user import User
from app.shared.clock import FixedClock
from tests.support.auth_fakes import BlockingAudit, RecordingAudit
from tests.support.temp_database import temporary_database, upgrade
from tests.support.unit_of_work import shared_engine, unit_of_work

pytestmark = pytest.mark.database

PLAZO = 10.0  # segundos; toda espera de Python de este módulo está acotada por él
LIMITE_SQL_MS = 8000  # menor que PLAZO: la base corta antes de que Python dé por colgado un hilo
AHORA = datetime(2026, 12, 10, 15, 0, tzinfo=UTC)
ANA = UUID("00000000-0000-0000-0000-000000000001")  # el ADMIN que ejecuta las altas
DESACTIVADO = UUID("00000000-0000-0000-0000-000000000002")

CORREO = "nuevo@empresa.com"
CORREO_CON_OTRA_FORMA = "  Nuevo@EMPRESA.com "  # normaliza al mismo correo


# Fixtures.


@pytest.fixture(scope="module")
def base(database_settings):
    """Una base temporal propia para todo el módulo: se crea, se migra y se elimina al final."""
    with temporary_database(database_settings, prepare=upgrade) as database:
        yield database


_CONFIGURACION: list = []


@pytest.fixture(autouse=True)
def configuracion(request):
    """Guarda la configuración de pytest para poder informar si hay que detener el proceso."""
    _CONFIGURACION[:] = [request.config]


@pytest.fixture(autouse=True)
def administrador(base):
    """Cada prueba parte de un único ADMIN activo (solo en la base temporal propia)."""
    with unit_of_work(base) as session:
        acotar(session)
        session.execute(text("DELETE FROM user_role"))
        session.execute(text("DELETE FROM app_user"))
        PostgresUserRepository(session).add(registrar(ANA, "ana@empresa.com", ("ADMIN",)))
    # Los hilos reutilizan este motor; se crea aquí, en el hilo principal, y no en una carrera.
    shared_engine(base)


def registrar(user_id, email, roles=("VIEWER",), name="Persona Prueba") -> User:
    return User.register(user_id=user_id, email=email, full_name=name, roles=roles, now=AHORA)


def acotar(conexion) -> int:
    """Primera sentencia de toda transacción de este módulo (sesión o conexión).

    Limita la espera de bloqueos y la duración de cada sentencia, y devuelve el PID de la sesión
    de la base (para identificarla en ``pg_locks``). ``SET LOCAL`` vale solo para la transacción.
    """
    conexion.execute(text(f"SET LOCAL lock_timeout = {LIMITE_SQL_MS}"))
    conexion.execute(text(f"SET LOCAL statement_timeout = {LIMITE_SQL_MS}"))
    return conexion.execute(text("SELECT pg_backend_pid()")).scalar_one()


def sembrar_desactivado(base, email=CORREO) -> None:
    desactivado = registrar(DESACTIVADO, email).deactivated(AHORA)
    with unit_of_work(base) as session:
        acotar(session)
        PostgresUserRepository(session).add(desactivado)


# Ayudas de hilos y esperas.


class Trabajador:
    """Un hilo que recoge su resultado o su excepción para que el principal los compruebe."""

    def __init__(self, nombre: str, tarea: Callable[[], object], inicio: threading.Event | None):
        self.nombre = nombre
        self.resultado: object = None
        self.error: BaseException | None = None
        self.revisado = False
        self._tarea = tarea
        self._inicio = inicio
        self._hilo = threading.Thread(target=self._ejecutar, name=nombre, daemon=True)

    def _ejecutar(self) -> None:
        try:
            if self._inicio is not None and not self._inicio.wait(PLAZO):
                raise TimeoutError(f"{self.nombre}: nadie dio la salida en {PLAZO} s.")
            self.resultado = self._tarea()
        except BaseException as error:  # se recoge para el hilo principal, nunca se pierde
            self.error = error

    @property
    def vivo(self) -> bool:
        return self._hilo.is_alive()

    def terminar(self) -> None:
        self._hilo.join(PLAZO)
        assert not self._hilo.is_alive(), f"{self.nombre}: no terminó en {PLAZO} s (¿colgado?)."

    def exito(self):
        self.terminar()
        self.revisado = True
        if self.error is not None:
            raise AssertionError(f"{self.nombre} falló: {self.error!r}") from self.error
        return self.resultado

    def rechazo(self, tipo: type[BaseException]) -> BaseException:
        self.terminar()
        self.revisado = True
        assert type(self.error) is tipo, (
            f"{self.nombre}: se esperaba {tipo.__name__} y fue "
            f"{type(self.error).__name__ if self.error else 'éxito'}."
        )
        return self.error


def _abortar(mensaje: str) -> None:
    """Hay hilos vivos que pueden seguir usando la base: no se limpia ni se sigue con otra prueba.

    Informa por el terminal de pytest (aunque la captura esté activa) y termina el proceso con
    un código distinto de cero, sin ejecutar la eliminación de la base temporal.
    """
    configuracion = _CONFIGURACION[0] if _CONFIGURACION else None
    informe = configuracion.pluginmanager.getplugin("terminalreporter") if configuracion else None
    if informe is not None:
        informe.write_line("")
        informe.write_line(mensaje, red=True, bold=True)
        informe._tw.flush()
    os._exit(70)


class Escenario:
    """Lanza hilos y garantiza, pase lo que pase, su liberación, su terminación y su revisión."""

    def __init__(self) -> None:
        self.inicio = threading.Event()
        self._trabajadores: list[Trabajador] = []
        self._retenidos: list[BlockingAudit] = []
        self._barreras: list[threading.Barrier] = []

    def retener(self, auditoria: BlockingAudit) -> BlockingAudit:
        """Registra una auditoría bloqueante para soltarla siempre al terminar."""
        self._retenidos.append(auditoria)
        return auditoria

    def barrera(self, partes: int) -> threading.Barrier:
        """Barrera con plazo, que se aborta siempre al terminar."""
        barrera = threading.Barrier(partes, timeout=PLAZO)
        self._barreras.append(barrera)
        return barrera

    def lanzar(self, nombre: str, tarea: Callable[[], object], *, esperar_salida=True):
        trabajador = Trabajador(nombre, tarea, self.inicio if esperar_salida else None)
        self._trabajadores.append(trabajador)
        trabajador._hilo.start()
        return trabajador

    def __enter__(self) -> "Escenario":
        return self

    def __exit__(self, tipo, valor, traza) -> bool:
        # Liberar todas las sincronizaciones: ningún hilo espera ya a nadie.
        self.inicio.set()
        for auditoria in self._retenidos:
            auditoria.release()
        for barrera in self._barreras:
            barrera.abort()
        for trabajador in self._trabajadores:
            trabajador._hilo.join(PLAZO)
        colgados = [t.nombre for t in self._trabajadores if t.vivo]
        if colgados:
            _abortar(
                f"HILOS SIN TERMINAR tras {PLAZO} s: {colgados}. Se detiene el proceso sin "
                "limpiar la base temporal ni ejecutar más pruebas."
            )
        sin_revisar = [t for t in self._trabajadores if t.error and not t.revisado]
        if sin_revisar:
            detalle = ", ".join(f"{t.nombre}: {t.error!r}" for t in sin_revisar)
            raise AssertionError(f"Excepciones de hilos sin comprobar: {detalle}") from valor
        return False


def candados_de_administracion(base) -> tuple[set[int], set[int]]:
    """(PID con el candado concedido, PID en espera), vistos desde otra conexión."""
    clave_alta, clave_baja = ADMINISTRATION_LOCK_KEY >> 32, ADMINISTRATION_LOCK_KEY & 0xFFFFFFFF
    with shared_engine(base).connect() as conexion:
        acotar(conexion)
        filas = conexion.execute(
            text(
                "SELECT pid, granted FROM pg_locks WHERE locktype = 'advisory' "
                "AND database = (SELECT oid FROM pg_database WHERE datname = current_database()) "
                "AND classid::bigint = :alta AND objid::bigint = :baja AND objsubid = 1"
            ),
            {"alta": clave_alta, "baja": clave_baja},
        ).all()
    return (
        {pid for pid, concedido in filas if concedido},
        {pid for pid, concedido in filas if not concedido},
    )


def esperar_candado(base, *, concedido_a: set[int], en_espera: int) -> set[int]:
    """Espera (con plazo) a que el candado esté concedido exactamente a esas sesiones y haya
    ``en_espera`` sesiones esperándolo. Devuelve los PID que esperan para identificarlos."""
    pausa = threading.Event()
    limite = datetime.now(UTC).timestamp() + PLAZO
    visto = candados_de_administracion(base)
    while visto[0] != concedido_a or len(visto[1]) != en_espera:
        assert datetime.now(UTC).timestamp() < limite, (
            f"pg_locks no mostró el candado concedido a {sorted(concedido_a)} con {en_espera} "
            f"en espera en {PLAZO} s; último estado (concedido, en espera): {visto}."
        )
        pausa.wait(0.05)  # sondeo acotado por el plazo; no es una pausa para ordenar hilos
        visto = candados_de_administracion(base)
    return visto[1]


def sin_candados_retenidos(base) -> None:
    assert candados_de_administracion(base) == (set(), set()), (
        "Quedó un candado retenido o en espera."
    )


class RepositorioEspia(PostgresUserRepository):
    """Repositorio de PRUEBA: el real, más un registro de llamadas y dos ajustes opcionales.

    ``con_candado=False`` convierte ``lock_administration`` en una operación vacía: solo existe
    aquí, para que la red de seguridad del índice único se ejerza de verdad. Con ``barrera``,
    cada hilo espera en ella justo después de la consulta de duplicado: ambos la han superado
    antes de que ninguno escriba. Solo se usa sin candado, donde ningún hilo puede bloquearse
    por él (si lo hiciera, la barrera esperaría a un hilo bloqueado).
    """

    def __init__(
        self,
        session,
        *,
        con_candado=True,
        barrera: threading.Barrier | None = None,
        barrera_conteo: threading.Barrier | None = None,
        bitacora: list | None = None,
    ):
        super().__init__(session)
        self.pid: int | None = None  # PID de la sesión de la base, lo fija quien lo crea
        self.aislamiento: str | None = None  # nivel de aislamiento de esta transacción
        self.llamadas: list[str] = []
        self.error_al_escribir: BaseException | None = None
        self._con_candado = con_candado
        self._barrera = barrera
        # Tras contar los ADMIN activos (la última lectura relevante) y antes de escribir.
        self._barrera_conteo = barrera_conteo
        self._bitacora = bitacora  # orden global de lecturas y escrituras entre hilos

    def _anotar(self, evento: str) -> None:
        self.llamadas.append(evento)
        if self._bitacora is not None:
            self._bitacora.append((self.pid, evento))  # list.append es atómico

    def count_active_admins(self) -> int:
        cuenta = super().count_active_admins()
        self._anotar(f"count_active_admins:{cuenta}")
        if self._barrera_conteo is not None:
            try:
                self._barrera_conteo.wait()
            except threading.BrokenBarrierError:
                raise AssertionError(
                    f"La barrera no se completó en {PLAZO} s:"
                    " el otro hilo no llegó al recuento de ADMIN activos."
                ) from None
        return cuenta

    def mark_deactivated(self, user_id, at):
        self._anotar("mark_deactivated")
        super().mark_deactivated(user_id, at)

    def remove_role(self, user_id, role):
        self._anotar("remove_role")
        super().remove_role(user_id, role)

    def lock_administration(self) -> None:
        self.llamadas.append("lock_administration")
        if self._con_candado:
            super().lock_administration()

    def find_by_email(self, email):
        encontrado = super().find_by_email(email)
        self.llamadas.append(f"find_by_email:{'existe' if encontrado else 'libre'}")
        if self._barrera is not None:
            try:
                self._barrera.wait()
            except threading.BrokenBarrierError:
                raise AssertionError(
                    f"La barrera no se completó en {PLAZO} s:"
                    " el otro hilo no llegó a la consulta."
                ) from None
        return encontrado

    def add(self, user):
        self.llamadas.append("add")
        try:
            super().add(user)
        except BaseException as error:
            self.error_al_escribir = error
            raise


def alta(base, correo) -> Callable:
    """Tarea de un hilo: un alta en su propia sesión y transacción. Devuelve el usuario creado."""
    return alta_con(base, RepositorioEspia, correo, {}, "alta")


def alta_con(base, fabrica, correo, repositorios, nombre, auditoria=None) -> Callable:
    """Como ``alta``, pero con el repositorio que construye ``fabrica(session)`` y, si se da,
    una auditoría propia (por ejemplo, la que retiene la transacción)."""

    def tarea():
        with unit_of_work(base) as session:
            pid = acotar(session)
            usuarios = fabrica(session)
            usuarios.pid = pid
            repositorios[nombre] = usuarios
            return UserAdministration(
                usuarios, auditoria or RecordingAudit(), FixedClock(AHORA), uuid4
            ).create_user(ANA, correo, "Persona Nueva", ["VIEWER"])

    return tarea


def persistido(base) -> dict[str, list[str]]:
    """Correo -> roles, leído desde una conexión nueva e independiente."""
    with shared_engine(base).connect() as conexion:
        acotar(conexion)
        filas = conexion.execute(
            text(
                "SELECT u.email, r.role FROM app_user u "
                "LEFT JOIN user_role r ON r.user_id = u.id ORDER BY u.email, r.role"
            )
        ).all()
    resultado: dict[str, list[str]] = {}
    for correo, rol in filas:
        resultado.setdefault(correo, [])
        if rol is not None:
            resultado[correo].append(rol)
    return resultado


def activos(base, email) -> list[bool]:
    with shared_engine(base).connect() as conexion:
        acotar(conexion)
        return list(
            conexion.execute(
                text("SELECT active FROM app_user WHERE email = :email"), {"email": email}
            ).scalars()
        )


# Criterio 7: dos altas simultáneas con el mismo correo (con el candado real).


def test_dos_altas_simultaneas_con_el_mismo_correo_dejan_un_solo_usuario(base):
    with Escenario() as escenario:
        primero = escenario.lanzar("alta-1", alta(base, CORREO))
        segundo = escenario.lanzar("alta-2", alta(base, CORREO_CON_OTRA_FORMA))
        escenario.inicio.set()
        resultados = [primero, segundo]
        for trabajador in resultados:
            trabajador.terminar()
        exitosos = [t for t in resultados if t.error is None]
        rechazados = [t for t in resultados if t.error is not None]
        assert len(exitosos) == 1, [t.error for t in resultados]
        exitosos[0].exito()
        rechazados[0].rechazo(errors.EmailAlreadyRegistered)

    assert persistido(base) == {"ana@empresa.com": ["ADMIN"], CORREO: ["VIEWER"]}
    sin_candados_retenidos(base)


# Criterio 7: el candado serializa; la espera se observa en pg_locks.


@pytest.mark.parametrize(
    ("correo_del_segundo", "duplicado"),
    [(CORREO_CON_OTRA_FORMA, True), ("otro@empresa.com", False)],
    ids=["mismo-correo-normalizado", "otro-correo"],
)
def test_el_candado_serializa_las_altas_y_la_espera_se_ve_en_pg_locks(
    base, correo_del_segundo, duplicado
):
    repositorios: dict[str, RepositorioEspia] = {}
    with Escenario() as escenario:
        retenida = escenario.retener(BlockingAudit(timeout=PLAZO))
        primero = escenario.lanzar(
            "alta-1",
            alta_con(base, RepositorioEspia, CORREO, repositorios, "primero", retenida),
            esperar_salida=False,
        )
        # El primero tiene el candado y su escritura sin confirmar: está dentro de la auditoría.
        retenida.wait_until_blocked()
        pid_primero = repositorios["primero"].pid
        esperar_candado(base, concedido_a={pid_primero}, en_espera=0)

        segundo = escenario.lanzar(
            "alta-2",
            alta_con(base, RepositorioEspia, correo_del_segundo, repositorios, "segundo"),
            esperar_salida=False,
        )
        esperando = esperar_candado(base, concedido_a={pid_primero}, en_espera=1)
        # Quien espera es la sesión del segundo, distinta de la del primero.
        assert esperando == {repositorios["segundo"].pid}
        assert repositorios["segundo"].pid != pid_primero

        # El segundo espera de verdad: sigue vivo y no ve nada del primero, que no confirmó.
        assert segundo.vivo and primero.vivo
        assert persistido(base) == {"ana@empresa.com": ["ADMIN"]}

        retenida.release()
        primero.exito()
        if duplicado:
            segundo.rechazo(errors.EmailAlreadyRegistered)
        else:
            segundo.exito()

    llamadas = repositorios["segundo"].llamadas
    assert llamadas[0] == "lock_administration"
    if duplicado:
        # Lo rechazó la consulta previa (ya veía el alta del primero): nunca llegó a escribir.
        assert "find_by_email:existe" in llamadas
        assert "add" not in llamadas
        assert persistido(base) == {"ana@empresa.com": ["ADMIN"], CORREO: ["VIEWER"]}
    else:
        assert "add" in llamadas
        assert persistido(base) == {
            "ana@empresa.com": ["ADMIN"],
            CORREO: ["VIEWER"],
            "otro@empresa.com": ["VIEWER"],
        }
    sin_candados_retenidos(base)


# Criterio 3 y 7: sin candado, la segunda escritura cae en el índice único.


def test_sin_candado_ambas_superan_la_consulta_y_el_indice_unico_rechaza_la_segunda(base):
    repositorios: dict[str, RepositorioEspia] = {}

    with Escenario() as escenario:
        barrera = escenario.barrera(2)

        def sin_candado(session):
            return RepositorioEspia(session, con_candado=False, barrera=barrera)

        hilos = [
            escenario.lanzar(
                nombre, alta_con(base, sin_candado, correo, repositorios, nombre)
            )
            for nombre, correo in (("alta-1", CORREO), ("alta-2", CORREO_CON_OTRA_FORMA))
        ]
        escenario.inicio.set()
        for hilo in hilos:
            hilo.terminar()
        exitosos = [h for h in hilos if h.error is None]
        rechazados = [h for h in hilos if h.error is not None]
        assert len(exitosos) == 1, [h.error for h in hilos]
        exitosos[0].exito()
        error = rechazados[0].rechazo(errors.EmailAlreadyRegistered)

    perdedor = repositorios[rechazados[0].nombre]
    # Superó la consulta previa (el correo estaba libre para él) y falló al escribir.
    assert "find_by_email:libre" in perdedor.llamadas
    assert perdedor.llamadas[-1] == "add"
    assert type(perdedor.error_al_escribir) is errors.EmailAlreadyRegistered
    assert error.__cause__ is None and error.__context__ is None
    assert "lock_administration" in perdedor.llamadas  # la operación vacía fue la que se llamó
    ganador = repositorios[exitosos[0].nombre]
    assert ganador.llamadas[-1] == "add" and ganador.error_al_escribir is None

    assert persistido(base) == {"ana@empresa.com": ["ADMIN"], CORREO: ["VIEWER"]}
    sin_candados_retenidos(base)


def test_el_repositorio_de_produccion_no_esta_sin_candado(base):
    """Control: el doble de prueba es el único que anula el candado; el real lo toma."""
    with unit_of_work(base) as session:
        pid = acotar(session)
        PostgresUserRepository(session).lock_administration()
        assert candados_de_administracion(base) == ({pid}, set())
    sin_candados_retenidos(base)


# Criterio 3: el correo de un desactivado sigue reservado, también ante solicitudes simultáneas.


def test_correo_de_un_desactivado_rechaza_altas_secuenciales(base):
    sembrar_desactivado(base)
    with Escenario() as escenario:
        trabajador = escenario.lanzar(
            "alta", alta(base, CORREO_CON_OTRA_FORMA), esperar_salida=False
        )
        trabajador.rechazo(errors.EmailAlreadyRegistered)

    assert activos(base, CORREO) == [False]
    assert len(persistido(base)) == 2


def test_correo_de_un_desactivado_rechaza_altas_simultaneas_con_candado(base):
    sembrar_desactivado(base)
    with Escenario() as escenario:
        hilos = [
            escenario.lanzar(nombre, alta(base, correo))
            for nombre, correo in (("alta-1", CORREO), ("alta-2", CORREO_CON_OTRA_FORMA))
        ]
        escenario.inicio.set()
        for hilo in hilos:
            hilo.rechazo(errors.EmailAlreadyRegistered)

    assert activos(base, CORREO) == [False]
    assert persistido(base) == {"ana@empresa.com": ["ADMIN"], CORREO: ["VIEWER"]}
    sin_candados_retenidos(base)


def test_correo_de_un_desactivado_rechaza_altas_simultaneas_sin_candado(base):
    """Sin candado ambas consultas ven al desactivado; la reserva no depende del candado."""
    sembrar_desactivado(base)
    repositorios: dict[str, RepositorioEspia] = {}

    with Escenario() as escenario:
        barrera = escenario.barrera(2)

        def sin_candado(session):
            return RepositorioEspia(session, con_candado=False, barrera=barrera)

        hilos = [
            escenario.lanzar(nombre, alta_con(base, sin_candado, correo, repositorios, nombre))
            for nombre, correo in (("alta-1", CORREO), ("alta-2", CORREO_CON_OTRA_FORMA))
        ]
        escenario.inicio.set()
        for hilo in hilos:
            hilo.rechazo(errors.EmailAlreadyRegistered)

    for repositorio in repositorios.values():
        assert "find_by_email:existe" in repositorio.llamadas
        assert "add" not in repositorio.llamadas
    assert activos(base, CORREO) == [False]
    assert persistido(base) == {"ana@empresa.com": ["ADMIN"], CORREO: ["VIEWER"]}
    sin_candados_retenidos(base)


def test_el_indice_unico_rechaza_el_correo_de_un_desactivado_aunque_la_consulta_no_lo_vea(base):
    """Red de seguridad directa: un repositorio cuya consulta no ve al desactivado."""
    sembrar_desactivado(base)

    class CiegoAlCorreo(RepositorioEspia):
        def find_by_email(self, email):
            self.llamadas.append("find_by_email:libre")
            return None

    repositorios: dict[str, RepositorioEspia] = {}
    with Escenario() as escenario:
        trabajador = escenario.lanzar(
            "alta",
            alta_con(base, CiegoAlCorreo, CORREO, repositorios, "alta"),
            esperar_salida=False,
        )
        trabajador.rechazo(errors.EmailAlreadyRegistered)

    assert type(repositorios["alta"].error_al_escribir) is errors.EmailAlreadyRegistered
    assert activos(base, CORREO) == [False]
    assert persistido(base) == {"ana@empresa.com": ["ADMIN"], CORREO: ["VIEWER"]}


# Criterio 16: el último ADMIN activo ante dos operaciones simultáneas.
#
# Dos ADMIN activos (ANA y BEA), cada uno con otro rol además de ADMIN para que ``LastRole`` no
# oculte la regla que se prueba. Siempre ANA ejecuta la primera operación (retenida con el candado
# tomado) y BEA la segunda. Combinaciones: ambas propias (cada uno actúa sobre sí mismo) o ambas
# cruzadas (cada uno sobre el otro), y cada operación puede ser una desactivación o la retirada de
# ADMIN; las combinaciones de distinto tipo son las mixtas. Una propia frente a una cruzada recae
# sobre el mismo usuario y falla por otra regla (``AlreadyDeactivated``, ``RoleNotAssigned``), que
# no es la que se prueba aquí.

BEA = UUID("00000000-0000-0000-0000-000000000003")
TIPOS = ("desactivar", "retirar")
COMBINACIONES = [(v, t1, t2) for v in ("propias", "cruzadas") for t1 in TIPOS for t2 in TIPOS]
IDS_COMBINACIONES = [f"{v}-{t1}+{t2}" for v, t1, t2 in COMBINACIONES]
READ_COMMITTED = "read committed"


def preparar_dos_administradores(base) -> dict:
    """Añade a ANA el rol VIEWER y crea a BEA (ADMIN y VIEWER). Devuelve el estado inicial."""
    with unit_of_work(base) as session:
        acotar(session)
        usuarios = PostgresUserRepository(session)
        usuarios.add_role(ANA, Role.VIEWER)
        usuarios.add(registrar(BEA, "bea@empresa.com", ("ADMIN", "VIEWER"), name="Bea"))
    inicial = estado(base)
    assert inicial == {ANA: (True, ["ADMIN", "VIEWER"]), BEA: (True, ["ADMIN", "VIEWER"])}
    return inicial


def estado(base) -> dict[UUID, tuple[bool, list[str]]]:
    """Id -> (activo, roles), leído desde una conexión nueva e independiente."""
    with shared_engine(base).connect() as conexion:
        acotar(conexion)
        filas = conexion.execute(
            text(
                "SELECT u.id, u.active, r.role FROM app_user u "
                "LEFT JOIN user_role r ON r.user_id = u.id ORDER BY u.id, r.role"
            )
        ).all()
    resultado: dict[UUID, tuple[bool, list[str]]] = {}
    for user_id, activo, rol in filas:
        _, roles = resultado.setdefault(UUID(str(user_id)), (activo, []))
        if rol is not None:
            roles.append(rol)
    return resultado


def administradores_activos(base) -> set[UUID]:
    return {i for i, (activo, roles) in estado(base).items() if activo and "ADMIN" in roles}


def con_efecto(previo: dict, tipo: str, objetivo: UUID) -> dict:
    """El estado tras aplicar una operación que no se rechaza."""
    activo, roles = previo[objetivo]
    if tipo == "desactivar":
        return {**previo, objetivo: (False, roles)}
    return {**previo, objetivo: (activo, [rol for rol in roles if rol != "ADMIN"])}


def objetivos(vinculo: str) -> tuple[UUID, UUID]:
    """Objetivo de la primera operación (de ANA) y de la segunda (de BEA)."""
    return (ANA, BEA) if vinculo == "propias" else (BEA, ANA)


def operacion(base, fabrica, tipo, actor, objetivo, repositorios, nombre, auditoria=None):
    """Tarea de un hilo: una desactivación o la retirada de ADMIN, en su sesión y transacción."""

    def tarea():
        with unit_of_work(base) as session:
            pid = acotar(session)
            usuarios = fabrica(session)
            usuarios.pid = pid
            # Aislamiento de ESTA conexión, no de la observadora.
            usuarios.aislamiento = session.execute(
                text("SELECT current_setting('transaction_isolation')")
            ).scalar_one()
            repositorios[nombre] = usuarios
            administracion = UserAdministration(
                usuarios, auditoria or RecordingAudit(), FixedClock(AHORA), uuid4
            )
            if tipo == "desactivar":
                return administracion.deactivate_user(actor, objetivo)
            return administracion.remove_role(actor, objetivo, "ADMIN")

    return tarea


@pytest.mark.parametrize(("vinculo", "tipo1", "tipo2"), COMBINACIONES, ids=IDS_COMBINACIONES)
def test_con_candado_la_segunda_operacion_espera_y_no_deja_cero_admin(
    base, vinculo, tipo1, tipo2
):
    inicial = preparar_dos_administradores(base)
    objetivo1, objetivo2 = objetivos(vinculo)
    esperado = errors.LastActiveAdmin if vinculo == "propias" else errors.NotAuthorized
    repositorios: dict[str, RepositorioEspia] = {}

    with Escenario() as escenario:
        retenida = escenario.retener(BlockingAudit(timeout=PLAZO))
        primero = escenario.lanzar(
            "primera",
            operacion(base, RepositorioEspia, tipo1, ANA, objetivo1, repositorios, "primero",
                      retenida),
            esperar_salida=False,
        )
        # La primera ya tiene el candado y su cambio sin confirmar: está dentro de la auditoría.
        retenida.wait_until_blocked()
        pid_primero = repositorios["primero"].pid
        esperar_candado(base, concedido_a={pid_primero}, en_espera=0)

        segundo = escenario.lanzar(
            "segunda",
            operacion(base, RepositorioEspia, tipo2, BEA, objetivo2, repositorios, "segundo"),
            esperar_salida=False,
        )
        esperando = esperar_candado(base, concedido_a={pid_primero}, en_espera=1)
        # Los PID concretos: el propietario es la primera y quien espera es la segunda.
        assert esperando == {repositorios["segundo"].pid}
        assert repositorios["segundo"].pid != pid_primero
        assert primero.vivo and segundo.vivo

        # Mientras la primera no confirma, desde fuera nada ha cambiado.
        assert estado(base) == inicial

        retenida.release()
        primero.exito()
        segundo.rechazo(esperado)  # el resultado concreto del escenario, no uno cualquiera

    # READ COMMITTED en las conexiones que participaron, no solo en una observadora.
    assert repositorios["primero"].aislamiento == READ_COMMITTED
    assert repositorios["segundo"].aislamiento == READ_COMMITTED

    primeras = repositorios["primero"].llamadas
    segundas = repositorios["segundo"].llamadas
    assert primeras[0] == "lock_administration" and segundas[0] == "lock_administration"
    assert "count_active_admins:2" in primeras  # la primera vio dos ADMIN activos
    if esperado is errors.LastActiveAdmin:
        # Tras esperar, la segunda ve lo confirmado por la primera: un solo ADMIN activo.
        assert "count_active_admins:1" in segundas
    else:
        assert not any(llamada.startswith("count_active_admins") for llamada in segundas)
    assert "mark_deactivated" not in segundas and "remove_role" not in segundas

    # Estado final desde una conexión independiente: solo cambió la primera operación.
    assert estado(base) == con_efecto(inicial, tipo1, objetivo1)
    superviviente = BEA if vinculo == "propias" else ANA
    assert administradores_activos(base) == {superviviente}
    sin_candados_retenidos(base)


@pytest.mark.parametrize(("vinculo", "tipo1", "tipo2"), COMBINACIONES, ids=IDS_COMBINACIONES)
def test_control_negativo_sin_candado_ambas_operaciones_dejan_cero_admin(
    base, vinculo, tipo1, tipo2
):
    """Con ``lock_administration`` anulado solo en el repositorio de prueba, el mismo escenario
    deja cero ADMIN activos: la prueba pasa porque detecta esa vulneración deliberada."""
    inicial = preparar_dos_administradores(base)
    objetivo1, objetivo2 = objetivos(vinculo)
    repositorios: dict[str, RepositorioEspia] = {}
    bitacora: list[tuple[int | None, str]] = []

    with Escenario() as escenario:
        # Ambas superan el recuento (la última lectura relevante) antes de que ninguna escriba.
        barrera = escenario.barrera(2)

        def sin_candado(session):
            return RepositorioEspia(
                session, con_candado=False, barrera_conteo=barrera, bitacora=bitacora
            )

        primero = escenario.lanzar(
            "primera", operacion(base, sin_candado, tipo1, ANA, objetivo1, repositorios, "primero")
        )
        segundo = escenario.lanzar(
            "segunda", operacion(base, sin_candado, tipo2, BEA, objetivo2, repositorios, "segundo")
        )
        escenario.inicio.set()
        primero.exito()
        segundo.exito()  # sin candado ninguna se rechaza

    for repositorio in repositorios.values():
        assert repositorio.aislamiento == READ_COMMITTED
        assert "count_active_admins:2" in repositorio.llamadas  # ambas vieron dos ADMIN activos
        assert repositorio.llamadas[0] == "lock_administration"  # la operación vacía
    # Orden global: los dos recuentos preceden a cualquier escritura.
    assert [evento for _, evento in bitacora[:2]] == ["count_active_admins:2"] * 2
    assert len({pid for pid, _ in bitacora[:2]}) == 2
    assert all(evento != "count_active_admins:2" for _, evento in bitacora[2:])

    final = con_efecto(con_efecto(inicial, tipo1, objetivo1), tipo2, objetivo2)
    assert estado(base) == final
    assert administradores_activos(base) == set()  # la vulneración: cero ADMIN activos
    sin_candados_retenidos(base)
