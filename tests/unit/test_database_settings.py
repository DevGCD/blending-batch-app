"""Captura de la configuración de pruebas."""

import pytest

from tests.support.database_settings import capture_database_settings

DE_ENTORNO = "postgresql+psycopg://u:clave-entorno-T06@host.invalid/postgres"
DE_ARCHIVO = "postgresql+psycopg://u:clave-archivo-T06@host.invalid/postgres"
DE_DESARROLLO = "postgresql+psycopg://u:clave-dev-T06@host.invalid/appweb_dev"


@pytest.fixture
def env_file(tmp_path):
    path = tmp_path / ".env"
    path.write_text(
        f"TEST_DATABASE_URL={DE_ARCHIVO}\nDATABASE_URL={DE_DESARROLLO}\n", encoding="utf-8"
    )
    return path


def test_el_entorno_prevalece(env_file):
    settings = capture_database_settings({"TEST_DATABASE_URL": DE_ENTORNO}, env_file)

    assert settings.url == DE_ENTORNO
    assert settings.forbidden_reason is None


@pytest.mark.parametrize("environ", [{}, {"TEST_DATABASE_URL": "   "}])
def test_si_falta_en_el_entorno_se_toma_del_archivo(environ, env_file):
    assert capture_database_settings(environ, env_file).url == DE_ARCHIVO


def test_nunca_se_usa_la_url_de_desarrollo(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(f"DATABASE_URL={DE_DESARROLLO}\n", encoding="utf-8")

    settings = capture_database_settings({"DATABASE_URL": DE_DESARROLLO}, env_file)

    assert settings.url is None


def test_en_blanco_cuenta_como_ausente(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("TEST_DATABASE_URL=\n", encoding="utf-8")

    assert capture_database_settings({}, env_file).url is None
    assert capture_database_settings({}, tmp_path / "no-existe").url is None


@pytest.mark.parametrize("app_env", ["production", " Production ", "otro-valor"])
def test_en_production_o_perfil_invalido_no_se_abre_el_archivo(app_env, env_file, monkeypatch):
    def prohibido(*args, **kwargs):
        raise AssertionError("no debe abrirse .env")

    monkeypatch.setattr("tests.support.database_settings.dotenv_values", prohibido)

    settings = capture_database_settings(
        {"APP_ENV": app_env, "TEST_DATABASE_URL": DE_ENTORNO}, env_file
    )

    assert settings.url is None
    assert "APP_ENV" in settings.forbidden_reason


def test_la_url_no_aparece_en_repr(env_file):
    settings = capture_database_settings({}, env_file)

    assert "clave-archivo-T06" not in repr(settings)
