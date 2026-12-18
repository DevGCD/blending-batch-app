"""Arquitectura del módulo de usuarios y roles. No necesita base de datos.

Fija la interfaz pública mínima de ``app.modules.auth``, la dirección de las dependencias entre
capas (leyendo los imports con ``ast``, sin importar los módulos), la ausencia de rutas HTTP de
usuarios y de una operación de borrado de usuarios. Que ``app/main.py``, ``app/config.py`` y
``requirements.txt`` no cambiaron durante F0-04 se comprueba contra una referencia de Git (ver la
revisión de la entrega), no en una prueba: depende del historial y no debe fallar en un clon sin él.
"""

import ast
import inspect
import json
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

import app.modules.auth as auth
from app.modules.auth import ports
from app.modules.auth.adapters import postgres_user_repository
from app.modules.auth.application import user_administration
from app.modules.auth.domain import errors, roles
from tests.support.auth_fakes import InMemoryUserRepository

REPO = Path(__file__).resolve().parents[2]
AUTH = REPO / "app" / "modules" / "auth"

# Dependencias que ni el dominio, ni la aplicación, ni los puertos pueden importar.
PROHIBIDOS = ("sqlalchemy", "fastapi", "psycopg", "psycopg2", "app.config", "app.main")

# Los adaptadores sí usan SQLAlchemy y el controlador de PostgreSQL; el resto les está prohibido.
PROHIBIDOS_ADAPTADORES = ("fastapi", "app.config", "app.main")

# Paquetes que no se importan «en bloque» desde dentro del módulo (se importa el submódulo).
PAQUETES = {"app", "app.shared", "app.modules", "app.modules.auth"}

DOMINIO = "app.modules.auth.domain"
PUERTOS = "app.modules.auth.ports"
APLICACION = "app.modules.auth.application"
ADAPTADORES = "app.modules.auth.adapters"

# Capa -> (archivos que la forman, prefijos de ``app.`` que puede importar).
CAPAS = {
    "dominio": (sorted((AUTH / "domain").glob("*.py")), (DOMINIO,)),
    "puertos": ([AUTH / "ports.py"], (DOMINIO,)),
    # La aplicación depende del dominio, de los puertos y solo del reloj compartido.
    "aplicacion": (
        sorted((AUTH / "application").glob("*.py")),
        (DOMINIO, PUERTOS, APLICACION, "app.shared.clock"),
    ),
    # Los adaptadores pueden depender de la aplicación (adapters -> application -> domain).
    "adaptadores": (
        sorted((AUTH / "adapters").glob("*.py")),
        (DOMINIO, PUERTOS, APLICACION, ADAPTADORES, "app.shared.types"),
    ),
    "paquete": ([AUTH / "__init__.py"], (DOMINIO, PUERTOS, APLICACION)),
}

NOMBRES_PUBLICOS = {
    "UserAdministration",
    "AuditAction",
    "AuditEvent",
    "AuditPort",
    "UserRepository",
    "Role",
    "AuthError",
    "AuthorizationError",
    "DuplicateError",
    "InvalidInputError",
    "NotFoundError",
    "StateConflictError",
    "AlreadyDeactivated",
    "EmailAlreadyRegistered",
    "InvalidEmail",
    "InvalidFullName",
    "InvalidRole",
    "LastActiveAdmin",
    "LastRole",
    "NotAuthorized",
    "RepeatedRole",
    "RoleAlreadyAssigned",
    "RoleNotAssigned",
    "RolesRequired",
    "UserDeactivated",
    "UserNotFound",
}


def _paquete_de(archivo: Path, raiz: Path) -> str:
    """Paquete al que pertenece el archivo, en notación de puntos (``__init__.py``: el propio)."""
    partes = list(archivo.relative_to(raiz).with_suffix("").parts)
    return ".".join(partes[:-1])


def _es_modulo(nombre: str, raiz: Path) -> bool:
    ruta = raiz.joinpath(*nombre.split("."))
    return ruta.with_suffix(".py").is_file() or (ruta / "__init__.py").is_file()


def _base_relativa(paquete: str, nivel: int, modulo: str | None) -> str:
    """Destino de un import relativo: ``nivel`` 1 es el propio paquete, 2 el que lo contiene..."""
    partes = paquete.split(".")
    if nivel - 1 >= len(partes):
        raise ValueError(f"el import relativo sale del paquete raíz ({'.' * nivel}{modulo or ''})")
    base = ".".join(partes[: len(partes) - (nivel - 1)])
    return f"{base}.{modulo}" if modulo else base


def _importaciones(archivo: Path, raiz: Path = REPO) -> list[str]:
    """Módulos que importa el archivo, con los imports relativos ya resueltos (también los que
    están dentro de funciones). ``from paquete import nombre`` cuenta como ``paquete.nombre`` si
    ``nombre`` es un submódulo del propio árbol; si no, como ``paquete``."""
    paquete = _paquete_de(archivo, raiz)
    modulos = []
    for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
        if isinstance(nodo, ast.Import):
            modulos.extend(alias.name for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom):
            if nodo.level:
                base = _base_relativa(paquete, nodo.level, nodo.module)
            else:
                base = nodo.module or ""
            for alias in nodo.names:
                candidato = f"{base}.{alias.name}"
                modulos.append(candidato if _es_modulo(candidato, raiz) else base)
    return modulos


def _violaciones(
    archivo: Path,
    permitidos: tuple[str, ...],
    raiz: Path = REPO,
    prohibidos: tuple[str, ...] = PROHIBIDOS,
) -> list[str]:
    """Imports del archivo que una capa no admite: infraestructura prohibida, ``app.`` fuera de
    lo permitido y paquetes importados en bloque."""
    violaciones = []
    for modulo in _importaciones(archivo, raiz):
        if any(_es(modulo, prohibido) for prohibido in prohibidos):
            violaciones.append(modulo)
        elif modulo in PAQUETES:
            violaciones.append(modulo)
        elif _es(modulo, "app") and not any(_es(modulo, p) for p in permitidos):
            violaciones.append(modulo)
    return violaciones


def _es(modulo: str, prefijo: str) -> bool:
    return modulo == prefijo or modulo.startswith(prefijo + ".")


def _ejecutar(codigo: str, subprocess_env) -> str:
    resultado = subprocess.run(
        [sys.executable, "-c", codigo],
        env=subprocess_env(),
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stderr
    return resultado.stdout


# Interfaz pública.


def test_la_interfaz_publica_es_exactamente_la_prevista():
    assert set(auth.__all__) == NOMBRES_PUBLICOS
    assert len(auth.__all__) == len(set(auth.__all__))
    # Lo que el paquete expone (sin contar submódulos) es lo que declara, y nada más.
    expuestos = {
        nombre
        for nombre, valor in vars(auth).items()
        if not nombre.startswith("_") and not isinstance(valor, ModuleType)
    }
    assert expuestos == NOMBRES_PUBLICOS


def test_cada_nombre_publico_es_el_objeto_original():
    originales = {
        "UserAdministration": user_administration.UserAdministration,
        "AuditAction": ports.AuditAction,
        "AuditEvent": ports.AuditEvent,
        "AuditPort": ports.AuditPort,
        "UserRepository": ports.UserRepository,
        "Role": roles.Role,
    }
    for nombre in NOMBRES_PUBLICOS - originales.keys():
        originales[nombre] = getattr(errors, nombre)
    for nombre, objeto in originales.items():
        assert getattr(auth, nombre) is objeto, nombre


def test_todos_los_errores_del_dominio_son_publicos():
    del_dominio = {
        nombre
        for nombre, valor in vars(errors).items()
        if inspect.isclass(valor)
        and issubclass(valor, Exception)
        and valor.__module__ == errors.__name__
    }
    assert del_dominio == {nombre for nombre in NOMBRES_PUBLICOS if hasattr(errors, nombre)}


def test_la_interfaz_publica_no_expone_adaptadores_ni_infraestructura():
    for nombre in auth.__all__:
        modulo = getattr(auth, nombre).__module__
        assert not _es(modulo, ADAPTADORES), nombre
        assert not any(_es(modulo, prohibido) for prohibido in PROHIBIDOS), nombre
        assert "postgres" not in nombre.lower() and "session" not in nombre.lower(), nombre
    # (Que importar el paquete no cargue los adaptadores lo comprueba la prueba del subproceso: el
    # módulo de pruebas ya los importó, y eso añade el atributo ``adapters`` al paquete.)
    assert not hasattr(auth, "PostgresUserRepository")


def test_importar_el_paquete_no_carga_infraestructura_ni_adaptadores(subprocess_env):
    salida = _ejecutar(
        "import sys, json\n"
        "import app.modules.auth\n"
        "print(json.dumps(sorted(sys.modules)))\n",
        subprocess_env,
    )
    cargados = json.loads(salida)
    infraestructura = [m for m in cargados if any(_es(m, p) for p in PROHIBIDOS)]
    assert infraestructura == []
    assert [m for m in cargados if _es(m, ADAPTADORES)] == []


# Dirección de las dependencias.


@pytest.mark.parametrize("capa", ["dominio", "puertos", "aplicacion", "paquete"])
def test_dominio_aplicacion_y_puertos_no_importan_infraestructura(capa):
    archivos, _ = CAPAS[capa]
    assert archivos, capa
    for archivo in archivos:
        for modulo in _importaciones(archivo):
            for prohibido in PROHIBIDOS:
                assert not _es(modulo, prohibido), f"{archivo.name} importa {modulo}"


@pytest.mark.parametrize("capa", list(CAPAS))
def test_cada_capa_solo_importa_las_dependencias_permitidas(capa):
    archivos, permitidos = CAPAS[capa]
    assert archivos, capa
    for archivo in archivos:
        prohibidos = PROHIBIDOS_ADAPTADORES if capa == "adaptadores" else PROHIBIDOS
        assert _violaciones(archivo, permitidos, prohibidos=prohibidos) == [], archivo.name


def test_solo_los_adaptadores_importan_sqlalchemy():
    importan = {
        archivo.relative_to(AUTH).as_posix()
        for archivo in AUTH.rglob("*.py")
        if any(_es(modulo, "sqlalchemy") for modulo in _importaciones(archivo))
    }
    assert importan
    assert all(ruta.startswith("adapters/") for ruta in importan), sorted(importan)


def test_la_aplicacion_solo_depende_de_app_shared_clock_fuera_del_modulo():
    for archivo in CAPAS["aplicacion"][0]:
        externos = {
            modulo
            for modulo in _importaciones(archivo)
            if _es(modulo, "app") and not _es(modulo, "app.modules.auth")
        }
        assert externos <= {"app.shared.clock"}, f"{archivo.name}: {sorted(externos)}"


# El analizador: imports relativos (también dentro de funciones), permitidos y prohibidos.

_ARBOL = (
    "app/__init__.py",
    "app/config.py",
    "app/shared/__init__.py",
    "app/shared/clock.py",
    "app/shared/database.py",
    "app/modules/__init__.py",
    "app/modules/auth/__init__.py",
    "app/modules/auth/ports.py",
    "app/modules/auth/domain/__init__.py",
    "app/modules/auth/domain/errors.py",
    "app/modules/auth/domain/roles.py",
    "app/modules/auth/domain/user.py",
    "app/modules/auth/application/__init__.py",
    "app/modules/auth/application/user_administration.py",
    "app/modules/auth/adapters/__init__.py",
    "app/modules/auth/adapters/postgres_tables.py",
)
_DOM = "app/modules/auth/domain/user.py"
_APL = "app/modules/auth/application/user_administration.py"

# (id, archivo, código, capa, imports que la capa no admite)
CASOS_ANALIZADOR = [
    ("dominio-relativo-a-un-modulo", _DOM, "from .errors import X", "dominio", []),
    ("dominio-relativo-a-submodulos", _DOM, "from . import errors, roles", "dominio", []),
    (
        "dominio-relativo-dentro-de-funcion",
        _DOM,
        "def f():\n    from .roles import Role\n    return Role",
        "dominio",
        [],
    ),
    ("dominio-hacia-puertos", _DOM, "from ..ports import X", "dominio", ["app.modules.auth.ports"]),
    (
        "dominio-hacia-config",
        _DOM,
        "from ....config import load_settings",
        "dominio",
        ["app.config"],
    ),
    (
        "dominio-hacia-adaptadores-dentro-de-funcion",
        _DOM,
        "def f():\n    from ..adapters.postgres_tables import app_user\n    return app_user",
        "dominio",
        ["app.modules.auth.adapters.postgres_tables"],
    ),
    ("dominio-hacia-sqlalchemy", _DOM, "import sqlalchemy", "dominio", ["sqlalchemy"]),
    (
        "adaptadores-usan-sqlalchemy-y-el-dominio",
        "app/modules/auth/adapters/postgres_tables.py",
        "from sqlalchemy import select\nfrom ..domain.roles import Role",
        "adaptadores",
        [],
    ),
    (
        "adaptadores-hacia-la-aplicacion",
        "app/modules/auth/adapters/postgres_tables.py",
        "from ..application.user_administration import UserAdministration",
        "adaptadores",
        [],
    ),
    (
        "dominio-hacia-la-aplicacion",
        _DOM,
        "from ..application.user_administration import UserAdministration",
        "dominio",
        ["app.modules.auth.application.user_administration"],
    ),
    (
        "puertos-hacia-la-aplicacion",
        "app/modules/auth/ports.py",
        "from .application import user_administration",
        "puertos",
        ["app.modules.auth.application.user_administration"],
    ),
    (
        "aplicacion-hacia-adaptadores-dentro-de-funcion",
        _APL,
        "def f():\n    from ..adapters.postgres_tables import app_user\n    return app_user",
        "aplicacion",
        ["app.modules.auth.adapters.postgres_tables"],
    ),
    ("aplicacion-hacia-puertos", _APL, "from ..ports import AuditPort", "aplicacion", []),
    ("aplicacion-hacia-puertos-como-submodulo", _APL, "from .. import ports", "aplicacion", []),
    ("aplicacion-hacia-dominio", _APL, "from ..domain.errors import X", "aplicacion", []),
    (
        "aplicacion-hacia-el-reloj",
        _APL,
        "from ....shared.clock import Clock",
        "aplicacion",
        [],
    ),
    (
        "aplicacion-hacia-el-reloj-dentro-de-funcion",
        _APL,
        "def f():\n    from ....shared import clock\n    return clock",
        "aplicacion",
        [],
    ),
    (
        "aplicacion-hacia-otro-modulo-compartido",
        _APL,
        "from ....shared import database",
        "aplicacion",
        ["app.shared.database"],
    ),
    (
        "aplicacion-hacia-adaptadores",
        _APL,
        "from ..adapters import postgres_tables",
        "aplicacion",
        ["app.modules.auth.adapters.postgres_tables"],
    ),
    (
        "aplicacion-importa-el-paquete-en-bloque",
        _APL,
        "from .. import UserAdministration",
        "aplicacion",
        ["app.modules.auth"],
    ),
    (
        "aplicacion-hacia-main",
        _APL,
        "def f():\n    from ....main import app\n    return app",
        "aplicacion",
        ["app.main"],
    ),
]


@pytest.fixture
def arbol(tmp_path):
    for ruta in _ARBOL:
        archivo = tmp_path / ruta
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text("", encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize(
    ("ruta", "codigo", "capa", "esperado"),
    [caso[1:] for caso in CASOS_ANALIZADOR],
    ids=[caso[0] for caso in CASOS_ANALIZADOR],
)
def test_el_analizador_resuelve_los_imports_relativos(arbol, ruta, codigo, capa, esperado):
    archivo = arbol / ruta
    archivo.write_text(codigo, encoding="utf-8")
    prohibidos = PROHIBIDOS_ADAPTADORES if capa == "adaptadores" else PROHIBIDOS
    assert _violaciones(archivo, CAPAS[capa][1], raiz=arbol, prohibidos=prohibidos) == esperado


def test_un_import_relativo_que_sale_del_paquete_raiz_es_un_error(arbol):
    archivo = arbol / _DOM
    archivo.write_text("from ......x import y", encoding="utf-8")  # el dominio tiene 4 niveles
    with pytest.raises(ValueError, match="sale del paquete raíz"):
        _importaciones(archivo, arbol)


def test_el_analizador_ve_los_imports_de_un_paquete_init(arbol):
    archivo = arbol / "app/modules/auth/domain/__init__.py"
    archivo.write_text("from .errors import X\nfrom ..ports import Y", encoding="utf-8")
    assert _importaciones(archivo, arbol) == [
        "app.modules.auth.domain.errors",
        "app.modules.auth.ports",
    ]


# Rutas HTTP.


RUTAS_PREVISTAS = {"/health", "/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"}


def test_las_rutas_son_solo_salud_y_documentacion(import_app_main):
    rutas = {ruta.path for ruta in import_app_main().app.routes}
    assert rutas == RUTAS_PREVISTAS


def test_la_aplicacion_no_carga_el_modulo_de_usuarios(subprocess_env):
    salida = _ejecutar(
        "import sys, json\n"
        "from app.main import app\n"
        "print(json.dumps({'rutas': sorted(r.path for r in app.routes),"
        " 'auth': sorted(m for m in sys.modules if m.startswith('app.modules'))}))\n",
        subprocess_env,
    )
    datos = json.loads(salida)
    assert set(datos["rutas"]) == RUTAS_PREVISTAS
    assert datos["auth"] == []  # F0-04 no monta nada en la aplicación


# Sin borrado de usuarios.

_BORRADO = re.compile(r"delete|remove_user|purge|erase|destroy|drop", re.IGNORECASE)


@pytest.mark.parametrize(
    "clase",
    [
        ports.UserRepository,
        postgres_user_repository.PostgresUserRepository,
        InMemoryUserRepository,
        user_administration.UserAdministration,
    ],
    ids=lambda clase: clase.__name__,
)
def test_ninguna_clase_ofrece_borrar_usuarios(clase):
    publicos = [nombre for nombre in dir(clase) if not nombre.startswith("_")]
    assert publicos
    assert [nombre for nombre in publicos if _BORRADO.search(nombre)] == []


def test_los_adaptadores_no_borran_filas_de_app_user():
    for archivo in CAPAS["adaptadores"][0]:
        codigo = archivo.read_text(encoding="utf-8")
        assert not re.search(r"DELETE\s+FROM\s+app_user", codigo, re.IGNORECASE)
        for nodo in ast.walk(ast.parse(codigo)):
            if (
                isinstance(nodo, ast.Call)
                and isinstance(nodo.func, ast.Name)
                and nodo.func.id == "delete"
            ):
                assert [ast.unparse(a) for a in nodo.args] != ["app_user"], archivo.name
    # El único borrado que existe es el de la asignación de un rol, no el de un usuario.
    codigo = (AUTH / "adapters" / "postgres_user_repository.py").read_text(encoding="utf-8")
    assert "delete(user_role)" in codigo
