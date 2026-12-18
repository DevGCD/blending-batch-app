"""Migraciones sin PostgreSQL: archivos, cadena de revisiones y errores de configuración."""

import ast
import io
import re

import pytest
from alembic import command
from alembic.config import Config
from alembic.operations import Operations
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory

from app.config import ConfigurationError
from app.shared.database import DatabaseError
from tests.support.temp_database import ALEMBIC_INI

PASSWORD = "clave-bd-ficticia-T07-4k7m"


def test_alembic_ini_no_contiene_url():
    contenido = ALEMBIC_INI.read_text(encoding="ascii")

    assert "sqlalchemy.url" not in contenido
    assert "://" not in contenido


def test_la_cadena_tiene_las_dos_revisiones_y_la_cabeza_es_0002():
    scripts = ScriptDirectory.from_config(Config(str(ALEMBIC_INI)))
    revisiones = list(scripts.walk_revisions())

    assert scripts.get_heads() == ["0002_users_roles"]
    assert [(r.revision, r.down_revision) for r in revisiones] == [
        ("0002_users_roles", "0001_base"),
        ("0001_base", None),
    ]


def _modulo_0002():
    scripts = ScriptDirectory.from_config(Config(str(ALEMBIC_INI)))
    return scripts.get_revision("0002_users_roles").module


def _sql(funcion):
    """DDL que generaría la migración en PostgreSQL, sin conectarse a ninguna base."""
    salida = io.StringIO()
    contexto = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": salida}
    )
    with Operations.context(contexto):
        funcion()
    return salida.getvalue()


def test_la_migracion_0002_no_importa_codigo_de_la_aplicacion():
    ruta = ALEMBIC_INI.parent / "migrations" / "versions" / "0002_users_roles.py"
    importados = []
    for nodo in ast.walk(ast.parse(ruta.read_text(encoding="utf-8"))):
        if isinstance(nodo, ast.Import):
            importados += [alias.name for alias in nodo.names]
        elif isinstance(nodo, ast.ImportFrom):
            importados.append(nodo.module or "")
    assert sorted(importados) == ["alembic", "sqlalchemy"]
    assert not any(nombre.split(".")[0] in ("app", "tests") for nombre in importados)


def test_upgrade_0002_crea_las_dos_tablas_con_los_tipos_y_nombres_del_plan():
    sql = _sql(_modulo_0002().upgrade)

    assert re.findall(r"CREATE TABLE (\w+)", sql) == ["app_user", "user_role"]
    for fragmento in (
        "id UUID NOT NULL",
        "email TEXT NOT NULL",
        "full_name TEXT NOT NULL",
        "active BOOLEAN DEFAULT true NOT NULL",
        "created_at TIMESTAMP WITH TIME ZONE NOT NULL",
        "deactivated_at TIMESTAMP WITH TIME ZONE,",
        "user_id UUID NOT NULL",
        "role TEXT NOT NULL",
        "CONSTRAINT pk_app_user PRIMARY KEY (id)",
        "CONSTRAINT uq_app_user_email UNIQUE (email)",
        "CONSTRAINT ck_app_user_email_lowercase CHECK (email = lower(email))",
        "CONSTRAINT ck_app_user_email_no_whitespace CHECK (email !~ '\\s')",
        "CONSTRAINT ck_app_user_full_name_not_blank CHECK (btrim(full_name) <> '')",
        "CONSTRAINT ck_app_user_active_deactivated_at CHECK "
        "((active AND deactivated_at IS NULL) OR (NOT active AND deactivated_at IS NOT NULL))",
        "CONSTRAINT pk_user_role PRIMARY KEY (user_id, role)",
        "CONSTRAINT fk_user_role_user_id FOREIGN KEY(user_id) REFERENCES app_user (id)",
        "CONSTRAINT ck_user_role_role CHECK (role IN ('ADMIN', 'SUPERVISOR', "
        "'FORMULA_ADMIN', 'RELEASE_APPROVER', 'VIEWER'))",
    ):
        assert fragmento in sql, fragmento


def test_upgrade_0002_no_crea_indices_ni_columnas_fuera_del_plan():
    sql = _sql(_modulo_0002().upgrade)

    assert "CREATE INDEX" not in sql.upper()
    assert "CREATE UNIQUE INDEX" not in sql.upper()
    assert "pin_hash" not in sql
    assert "initials" not in sql
    assert "ON DELETE" not in sql.upper()


def test_downgrade_0002_elimina_user_role_y_despues_app_user():
    sql = _sql(_modulo_0002().downgrade)

    assert re.findall(r"DROP TABLE (\w+)", sql) == ["user_role", "app_user"]


def test_la_revision_base_no_ejecuta_operaciones():
    """Sin contexto de Alembic, cualquier operación de ``op`` lanzaría una excepción."""
    scripts = ScriptDirectory.from_config(Config(str(ALEMBIC_INI)))
    modulo = scripts.get_revision("0001_base").module

    assert modulo.upgrade() is None
    assert modulo.downgrade() is None


def test_sin_database_url_el_error_nombra_la_variable():
    with pytest.raises(DatabaseError, match="DATABASE_URL"):
        command.upgrade(Config(str(ALEMBIC_INI)), "head")


def test_no_usa_test_database_url_como_respaldo(monkeypatch):
    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql+psycopg://u:c@host.invalid/postgres")

    with pytest.raises(DatabaseError, match="Falta la variable DATABASE_URL"):
        command.upgrade(Config(str(ALEMBIC_INI)), "head")


def test_url_mal_formada_no_revela_la_clave(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"esto no es una url {PASSWORD}")

    with pytest.raises(DatabaseError, match="DATABASE_URL") as error:
        command.upgrade(Config(str(ALEMBIC_INI)), "head")

    assert PASSWORD not in str(error.value)


def test_production_sin_database_url(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "ficticia")

    with pytest.raises(ConfigurationError, match="DATABASE_URL"):
        command.upgrade(Config(str(ALEMBIC_INI)), "head")


def test_el_modo_sql_se_rechaza():
    with pytest.raises(DatabaseError, match="--sql"):
        command.upgrade(Config(str(ALEMBIC_INI)), "head", sql=True)
