"""Controles de las bases temporales con un servidor simulado: no necesitan PostgreSQL."""

import re
from dataclasses import replace

import pytest

from tests.support import temp_database
from tests.support.database_settings import CapturedDatabaseSettings
from tests.support.foreign_database import PREFIXES, foreign_databases
from tests.support.temp_database import (
    NAME_PATTERN,
    CreatedDatabase,
    RoleAttributes,
    TemporaryDatabaseError,
    generate_name,
    temporary_database,
)

PASSWORD = "clave-bd-ficticia-T06-8s2p"
SETTINGS = CapturedDatabaseSettings(
    url=f"postgresql+psycopg://appweb_test:{PASSWORD}@host.invalid/postgres"
)
CORRECTO = RoleAttributes(
    createdb=True,
    superuser=False,
    createrole=False,
    replication=False,
    bypassrls=False,
    memberships=(),
)


class FakeResult:
    def __init__(self, row):
        self.row = row

    def one_or_none(self):
        return self.row


class FakeServer:
    """Registra las sentencias y responde a la consulta de ``pg_database``."""

    def __init__(self, oid=1234, owned=True, fail_on=(), fail_dispose=False):
        self.statements = []
        self.engines = 0
        self.fail_dispose = fail_dispose
        self.oid = oid
        self.owned = owned
        self.fail_on = fail_on

    def engine_factory(self, url, variable):
        self.engines += 1
        return FakeEngine(self, self.engines)


class FakeEngine:
    def __init__(self, server, number=0):
        self.server = server
        self.number = number

    def connect(self):
        return FakeConnection(self.server)

    def dispose(self):
        # El motor 1 es el administrativo; los siguientes son de quien usa la base.
        if self.number > 1:
            self.server.statements.append(f"DISPOSE {self.number}")
            if self.server.fail_dispose:
                raise RuntimeError("fallo simulado al liberar")


class FakeConnection:
    def __init__(self, server):
        self.server = server

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execution_options(self, **options):
        return self

    def execute(self, statement, parameters=None):
        sql = str(statement)
        self.server.statements.append(sql)
        if any(sql.startswith(prefix) for prefix in self.server.fail_on):
            raise RuntimeError(f"fallo simulado en {sql.split()[0]}")
        return FakeResult((self.server.oid, self.server.owned))


@pytest.fixture
def rol(monkeypatch):
    def _definir(attributes):
        monkeypatch.setattr(temp_database, "read_role_attributes", lambda connection: attributes)

    _definir(CORRECTO)
    return _definir


def ejecutadas(server, prefix):
    return [sql for sql in server.statements if sql.startswith(prefix)]


def test_nombres_unicos_y_con_el_patron():
    nombres = {generate_name() for _ in range(50)}

    assert len(nombres) == 50
    for nombre in nombres:
        assert NAME_PATTERN.fullmatch(nombre)
        assert re.fullmatch(r"appweb_test_\d{14}_[0-9a-f]{8}", nombre)


@pytest.mark.parametrize(
    ("cambio", "condicion"),
    [
        ({"superuser": True}, "SUPERUSER"),
        ({"createrole": True}, "CREATEROLE"),
        ({"replication": True}, "REPLICATION"),
        ({"bypassrls": True}, "BYPASSRLS"),
        ({"memberships": ("otro_rol",)}, "miembro"),
        ({"createdb": False}, "CREATEDB"),
    ],
)
def test_privilegios_incorrectos_no_llegan_a_create_database(rol, cambio, condicion):
    rol(replace(CORRECTO, **cambio))
    server = FakeServer()

    with pytest.raises(TemporaryDatabaseError, match=condicion) as error:
        with temporary_database(SETTINGS, engine_factory=server.engine_factory):
            pytest.fail("no debe entrar")

    assert not ejecutadas(server, "CREATE DATABASE")
    assert PASSWORD not in str(error.value)


@pytest.mark.parametrize(
    ("settings", "texto"),
    [
        (CapturedDatabaseSettings(url=None), "TEST_DATABASE_URL"),
        (CapturedDatabaseSettings(url=None, forbidden_reason="APP_ENV=production"), "APP_ENV"),
        (replace(SETTINGS, forbidden_reason="APP_ENV=production"), "APP_ENV"),
    ],
)
def test_sin_url_o_prohibido_no_se_conecta(settings, texto):
    def no_conectar(url, variable):
        raise AssertionError("no debe crearse el motor")

    with pytest.raises(TemporaryDatabaseError, match=texto):
        with temporary_database(settings, engine_factory=no_conectar):
            pytest.fail("no debe entrar")


def test_crea_revoca_y_elimina_solo_su_base(rol):
    server = FakeServer()

    with temporary_database(SETTINGS, engine_factory=server.engine_factory) as database:
        assert not ejecutadas(server, "DROP DATABASE")
        assert database.url.endswith("/" + database.name)
        assert PASSWORD not in repr(database)

    assert ejecutadas(server, "CREATE DATABASE") == [
        f'CREATE DATABASE "{database.name}" TEMPLATE template0'
    ]
    assert ejecutadas(server, "REVOKE") == [
        f'REVOKE CONNECT, TEMPORARY ON DATABASE "{database.name}" FROM PUBLIC'
    ]
    assert ejecutadas(server, "DROP DATABASE") == [
        f'DROP DATABASE "{database.name}" WITH (FORCE)'
    ]


@pytest.mark.parametrize("momento", ["revoke", "preparacion", "cuerpo"])
def test_un_fallo_posterior_a_crear_elimina_la_base_y_conserva_el_error(rol, momento):
    server = FakeServer(fail_on=("REVOKE",) if momento == "revoke" else ())

    def preparar(database):
        if momento == "preparacion":
            raise RuntimeError("fallo simulado de preparación")

    with pytest.raises(RuntimeError, match="fallo simulado"):
        with temporary_database(SETTINGS, prepare=preparar, engine_factory=server.engine_factory):
            if momento == "cuerpo":
                raise RuntimeError("fallo simulado en la prueba")

    assert len(ejecutadas(server, "DROP DATABASE")) == 1


def test_si_falla_create_database_no_se_elimina_nada(rol):
    server = FakeServer(fail_on=("CREATE DATABASE",))

    with pytest.raises(TemporaryDatabaseError, match="appweb_test_"):
        with temporary_database(SETTINGS, engine_factory=server.engine_factory):
            pytest.fail("no debe entrar")

    assert not ejecutadas(server, "DROP DATABASE")


def test_si_falla_la_eliminacion_se_informa_el_nombre(rol):
    server = FakeServer(fail_on=("DROP DATABASE",))

    with pytest.raises(TemporaryDatabaseError) as error:
        with temporary_database(SETTINGS, engine_factory=server.engine_factory) as database:
            pass

    assert database.name in str(error.value)


def test_si_fallan_prueba_y_eliminacion_se_conserva_el_error_original(rol):
    server = FakeServer(fail_on=("DROP DATABASE",))

    with pytest.raises(RuntimeError, match="original") as error:
        with temporary_database(SETTINGS, engine_factory=server.engine_factory) as database:
            raise RuntimeError("error original")

    assert any(database.name in note for note in error.value.__notes__)


@pytest.mark.parametrize("cambio", [{"oid": 9999}, {"owned": False}])
def test_no_elimina_si_cambia_el_oid_o_el_propietario(rol, cambio):
    server = FakeServer()

    with pytest.raises(TemporaryDatabaseError, match="No se elimina"):
        with temporary_database(SETTINGS, engine_factory=server.engine_factory):
            for name, value in cambio.items():
                setattr(server, name, value)

    assert not ejecutadas(server, "DROP DATABASE")


@pytest.mark.parametrize(
    "nombre",
    ["appweb_dev", "postgres", "appweb_test_ajena", "appweb_test_20261204000000_0123abcd"],
)
def test_no_elimina_una_base_que_esta_ejecucion_no_creo(nombre):
    server = FakeServer()

    with pytest.raises(TemporaryDatabaseError, match="No se elimina"):
        temp_database.drop_temporary_database(
            FakeEngine(server), CreatedDatabase(name=nombre, oid=server.oid)
        )

    assert server.statements == []


def posiciones(server):
    return [sql.split()[0] for sql in server.statements if sql.startswith(("DISPOSE", "DROP"))]


@pytest.mark.parametrize("momento", [None, "preparacion", "cuerpo"])
def test_los_motores_se_liberan_antes_de_eliminar(rol, momento):
    server = FakeServer()

    def preparar(database):
        database.create_engine()
        if momento == "preparacion":
            raise RuntimeError("fallo simulado")

    def recorrer():
        with temporary_database(
            SETTINGS, prepare=preparar, engine_factory=server.engine_factory
        ) as database:
            database.create_engine()
            if momento == "cuerpo":
                raise RuntimeError("fallo simulado")

    if momento is None:
        recorrer()
    else:
        with pytest.raises(RuntimeError, match="fallo simulado"):
            recorrer()

    motores = 1 if momento == "preparacion" else 2
    assert posiciones(server) == ["DISPOSE"] * motores + ["DROP"]


def test_si_falla_la_liberacion_se_avisa_y_se_elimina_igual(rol):
    server = FakeServer(fail_dispose=True)

    with pytest.warns(UserWarning, match="No se pudo liberar"):
        with temporary_database(SETTINGS, engine_factory=server.engine_factory) as database:
            database.create_engine()

    assert posiciones(server) == ["DISPOSE", "DROP"]


@pytest.mark.parametrize("cambio", [{"superuser": True}, {"createdb": False}])
def test_ficticias_con_privilegios_incorrectos_no_crean_nada(rol, cambio):
    rol(replace(CORRECTO, **cambio))
    server = FakeServer()

    with pytest.raises(TemporaryDatabaseError, match="no es válida"):
        with foreign_databases(SETTINGS, engine_factory=server.engine_factory) as create:
            create(PREFIXES[0])

    assert not ejecutadas(server, "CREATE DATABASE")
    assert not ejecutadas(server, "DROP DATABASE")


def test_ficticias_se_eliminan_las_creadas(rol):
    server = FakeServer()

    with foreign_databases(SETTINGS, engine_factory=server.engine_factory) as create:
        nombres = [create(prefix) for prefix in PREFIXES]

    assert ejecutadas(server, "DROP DATABASE") == [
        f'DROP DATABASE "{nombre}" WITH (FORCE)' for nombre in nombres
    ]


@pytest.mark.parametrize("cambio", [{"oid": 9999}, {"owned": False}])
def test_ficticia_sustituida_no_se_elimina_y_se_informa(rol, cambio):
    server = FakeServer()

    with pytest.raises(TemporaryDatabaseError, match="sin eliminar") as error:
        with foreign_databases(SETTINGS, engine_factory=server.engine_factory) as create:
            nombre = create(PREFIXES[0])
            for name, value in cambio.items():
                setattr(server, name, value)

    assert nombre in str(error.value)
    assert not ejecutadas(server, "DROP DATABASE")


def test_un_fallo_al_eliminar_no_detiene_las_demas_y_conserva_el_error(rol):
    server = FakeServer(fail_on=('DROP DATABASE "zz_ajena',))

    with pytest.raises(RuntimeError, match="original") as error:
        with foreign_databases(SETTINGS, engine_factory=server.engine_factory) as create:
            primera = create("zz_ajena")
            segunda = create("appweb_test_ajena")
            raise RuntimeError("error original")

    assert len(ejecutadas(server, "DROP DATABASE")) == 2
    notas = " ".join(error.value.__notes__)
    assert primera in notas
    assert segunda not in notas


@pytest.mark.parametrize("prefix", ["appweb_dev", "postgres", 'zz_ajena"; --'])
def test_ficticias_rechazan_otros_prefijos(rol, prefix):
    server = FakeServer()

    with pytest.raises(TemporaryDatabaseError, match="no permitido"):
        with foreign_databases(SETTINGS, engine_factory=server.engine_factory) as create:
            create(prefix)

    assert server.statements == []
