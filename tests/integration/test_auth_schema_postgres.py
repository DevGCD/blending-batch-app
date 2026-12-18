"""Restricciones de ``app_user`` y ``user_role`` comprobadas por la propia base.

Solo sobre una base temporal propia, migrada hasta la cabeza. Cada infracción se prueba en su
propia transacción, que se revierte siempre, con todo lo demás válido, y se comprueba **qué
restricción** la rechazó (``diag.constraint_name``), no solo que fallara.
"""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from tests.support.temp_database import temporary_database, upgrade

pytestmark = pytest.mark.database

AHORA = datetime(2026, 12, 10, 15, 0, tzinfo=UTC)
ROLES = ["ADMIN", "SUPERVISOR", "FORMULA_ADMIN", "RELEASE_APPROVER", "VIEWER"]

INSERTAR_USUARIO = text(
    "INSERT INTO app_user (id, email, full_name, active, created_at, deactivated_at) "
    "VALUES (:id, :email, :full_name, :active, :created_at, :deactivated_at)"
)
INSERTAR_ROL = text("INSERT INTO user_role (user_id, role) VALUES (:user_id, :role)")


@pytest.fixture(scope="module")
def base(database_settings):
    """Una base temporal propia para todo el módulo: se crea, se migra y se elimina al final."""
    with temporary_database(database_settings, prepare=upgrade) as database:
        yield database


@pytest.fixture
def conexion(base):
    """Conexión con una transacción que se revierte siempre: ninguna prueba deja filas."""
    engine = base.create_engine()
    with engine.connect() as connection:
        transaccion = connection.begin()
        try:
            yield connection
        finally:
            transaccion.rollback()


def usuario(**cambios):
    datos = {
        "id": uuid4(),
        "email": "ana@empresa.com",
        "full_name": "Ana López",
        "active": True,
        "created_at": AHORA,
        "deactivated_at": None,
    }
    return datos | cambios


def insertar(conexion, **cambios):
    datos = usuario(**cambios)
    conexion.execute(INSERTAR_USUARIO, datos)
    return datos["id"]


def rechazada_por(conexion, sentencia, parametros, restriccion):
    """La sentencia falla y la causa es exactamente ``restriccion``."""
    savepoint = conexion.begin_nested()
    with pytest.raises(IntegrityError) as error:
        conexion.execute(sentencia, parametros)
    savepoint.rollback()
    assert error.value.orig.diag.constraint_name == restriccion


def test_los_datos_validos_se_aceptan(conexion):
    activo = insertar(conexion)
    baja = insertar(conexion, email="luis@empresa.com", active=False, deactivated_at=AHORA)
    for rol in ROLES:
        conexion.execute(INSERTAR_ROL, {"user_id": activo, "role": rol})
    conexion.execute(INSERTAR_ROL, {"user_id": baja, "role": "VIEWER"})

    assert conexion.execute(text("SELECT count(*) FROM app_user")).scalar_one() == 2
    assert conexion.execute(text("SELECT count(*) FROM user_role")).scalar_one() == 6


def test_active_es_verdadero_por_defecto(conexion):
    identificador = uuid4()
    conexion.execute(
        text(
            "INSERT INTO app_user (id, email, full_name, created_at) "
            "VALUES (:id, 'por.defecto@empresa.com', 'Por Defecto', :created_at)"
        ),
        {"id": identificador, "created_at": AHORA},
    )
    fila = conexion.execute(
        text("SELECT active, deactivated_at FROM app_user WHERE id = :id"), {"id": identificador}
    ).one()
    assert tuple(fila) == (True, None)


def test_la_estructura_coincide_con_el_plan(conexion):
    columnas = conexion.execute(
        text(
            "SELECT table_name, column_name, data_type, is_nullable FROM information_schema.columns "
            "WHERE table_schema = 'public' AND table_name IN ('app_user', 'user_role') "
            "ORDER BY table_name, ordinal_position"
        )
    ).all()
    assert [tuple(c) for c in columnas] == [
        ("app_user", "id", "uuid", "NO"),
        ("app_user", "email", "text", "NO"),
        ("app_user", "full_name", "text", "NO"),
        ("app_user", "active", "boolean", "NO"),
        ("app_user", "created_at", "timestamp with time zone", "NO"),
        ("app_user", "deactivated_at", "timestamp with time zone", "YES"),
        ("user_role", "user_id", "uuid", "NO"),
        ("user_role", "role", "text", "NO"),
    ]
    restricciones = conexion.execute(
        text(
            "SELECT conname FROM pg_constraint "
            "WHERE conrelid IN ('public.app_user'::regclass, 'public.user_role'::regclass) "
            # PostgreSQL 18 registra también los NOT NULL (contype 'n', con nombre generado);
            # aquí solo se comprueban las claves y las restricciones nombradas por la migración.
            "AND contype IN ('p', 'u', 'f', 'c')"
        )
    ).scalars()
    # Se compara como conjunto: el orden de texto depende de la colación de la base.
    assert sorted(restricciones) == sorted(
        [
            "pk_app_user",
            "uq_app_user_email",
            "ck_app_user_email_lowercase",
            "ck_app_user_email_no_whitespace",
            "ck_app_user_full_name_not_blank",
            "ck_app_user_active_deactivated_at",
            "pk_user_role",
            "fk_user_role_user_id",
            "ck_user_role_role",
        ]
    )


def test_no_hay_mas_indices_que_los_de_las_claves_y_el_correo(conexion):
    indices = conexion.execute(
        text(
            "SELECT indexname FROM pg_indexes WHERE schemaname = 'public' "
            "AND tablename IN ('app_user', 'user_role')"
        )
    ).scalars()
    assert sorted(indices) == ["pk_app_user", "pk_user_role", "uq_app_user_email"]


def test_un_correo_duplicado_se_rechaza(conexion):
    insertar(conexion)
    rechazada_por(conexion, INSERTAR_USUARIO, usuario(), "uq_app_user_email")


@pytest.mark.parametrize("correo", ["Ana@empresa.com", "ANA@EMPRESA.COM", "aNa@empresa.com"])
def test_un_correo_con_mayusculas_se_rechaza(conexion, correo):
    rechazada_por(
        conexion, INSERTAR_USUARIO, usuario(email=correo), "ck_app_user_email_lowercase"
    )


@pytest.mark.parametrize(
    "correo",
    [
        " ana@empresa.com",
        "ana@empresa.com ",
        "ana @empresa.com",
        "\tana@empresa.com",
        "ana\t@empresa.com",
        "ana@empresa.com\n",
        "ana@empre\nsa.com",
    ],
)
def test_un_correo_con_espacio_tabulador_o_salto_se_rechaza(conexion, correo):
    rechazada_por(
        conexion, INSERTAR_USUARIO, usuario(email=correo), "ck_app_user_email_no_whitespace"
    )


@pytest.mark.parametrize("nombre", ["", " ", "   "])
def test_un_nombre_vacio_se_rechaza(conexion, nombre):
    rechazada_por(
        conexion, INSERTAR_USUARIO, usuario(full_name=nombre), "ck_app_user_full_name_not_blank"
    )


def test_activo_con_fecha_de_baja_se_rechaza(conexion):
    rechazada_por(
        conexion,
        INSERTAR_USUARIO,
        usuario(active=True, deactivated_at=AHORA),
        "ck_app_user_active_deactivated_at",
    )


def test_inactivo_sin_fecha_de_baja_se_rechaza(conexion):
    rechazada_por(
        conexion,
        INSERTAR_USUARIO,
        usuario(active=False, deactivated_at=None),
        "ck_app_user_active_deactivated_at",
    )


def test_actualizar_deja_la_coherencia_en_ambos_sentidos(conexion):
    identificador = insertar(conexion)
    actualizar = text("UPDATE app_user SET active = :active, deactivated_at = :fecha WHERE id = :id")
    for active, fecha in ((False, None), (True, AHORA)):
        rechazada_por(
            conexion,
            actualizar,
            {"id": identificador, "active": active, "fecha": fecha},
            "ck_app_user_active_deactivated_at",
        )
    conexion.execute(actualizar, {"id": identificador, "active": False, "fecha": AHORA})
    assert conexion.execute(
        text("SELECT active FROM app_user WHERE id = :id"), {"id": identificador}
    ).scalar_one() is False


@pytest.mark.parametrize("rol", ["SUPERUSER", "admin", "Admin", "ADMIN ", "", "viewer"])
def test_un_rol_fuera_de_los_cinco_se_rechaza(conexion, rol):
    identificador = insertar(conexion)
    rechazada_por(
        conexion, INSERTAR_ROL, {"user_id": identificador, "role": rol}, "ck_user_role_role"
    )


def test_un_rol_repetido_para_el_mismo_usuario_se_rechaza(conexion):
    identificador = insertar(conexion)
    conexion.execute(INSERTAR_ROL, {"user_id": identificador, "role": "VIEWER"})
    rechazada_por(
        conexion, INSERTAR_ROL, {"user_id": identificador, "role": "VIEWER"}, "pk_user_role"
    )


def test_el_mismo_rol_en_dos_usuarios_distintos_se_acepta(conexion):
    uno = insertar(conexion)
    otro = insertar(conexion, email="luis@empresa.com")
    conexion.execute(INSERTAR_ROL, {"user_id": uno, "role": "VIEWER"})
    conexion.execute(INSERTAR_ROL, {"user_id": otro, "role": "VIEWER"})


def test_un_rol_de_un_usuario_inexistente_se_rechaza(conexion):
    rechazada_por(
        conexion,
        INSERTAR_ROL,
        {"user_id": uuid4(), "role": "VIEWER"},
        "fk_user_role_user_id",
    )


def test_no_se_puede_borrar_un_usuario_con_roles(conexion):
    identificador = insertar(conexion)
    conexion.execute(INSERTAR_ROL, {"user_id": identificador, "role": "VIEWER"})
    rechazada_por(
        conexion,
        text("DELETE FROM app_user WHERE id = :id"),
        {"id": identificador},
        "fk_user_role_user_id",
    )


@pytest.mark.parametrize("columna", ["email", "full_name", "created_at"])
def test_las_columnas_obligatorias_no_admiten_nulos(conexion, columna):
    savepoint = conexion.begin_nested()
    with pytest.raises(IntegrityError) as error:
        conexion.execute(INSERTAR_USUARIO, usuario(**{columna: None}))
    savepoint.rollback()
    assert error.value.orig.diag.column_name == columna


def test_active_no_admite_nulo(conexion):
    savepoint = conexion.begin_nested()
    with pytest.raises(IntegrityError) as error:
        conexion.execute(INSERTAR_USUARIO, usuario(active=None))
    savepoint.rollback()
    assert error.value.orig.diag.column_name == "active"


@pytest.mark.parametrize("columna", ["user_id", "role"])
def test_user_role_no_admite_nulos(conexion, columna):
    identificador = insertar(conexion)
    parametros = {"user_id": identificador, "role": "VIEWER"} | {columna: None}
    savepoint = conexion.begin_nested()
    with pytest.raises(IntegrityError) as error:
        conexion.execute(INSERTAR_ROL, parametros)
    savepoint.rollback()
    assert error.value.orig.diag.column_name == columna
