"""Arranque de la aplicación en subprocesos con entorno controlado."""

import subprocess
import sys

import pytest

SECRET = "clave-ficticia-T06-7h4m1"  # Valor ficticio, no vacío y reconocible.
# URL ficticia con credenciales reconocibles; no apunta a ningún servidor.
DB_PASSWORD = "clave-bd-ficticia-5m8n"
DB_URL = f"postgresql+psycopg://usuario_ficticio:{DB_PASSWORD}@host.invalid:5432/base_ficticia"
TIMEOUT_SEGUNDOS = 30

IMPORTAR = [sys.executable, "-c", "import app.main"]
UVICORN = [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "0"]  # Sin --reload.


@pytest.fixture
def ejecutar(subprocess_env, tmp_path):
    """Ejecuta un comando con entorno mínimo y directorio temporal; un timeout es un fallo."""

    def _ejecutar(comando, **variables):
        entorno = subprocess_env(PYTHONIOENCODING="utf-8", **variables)
        try:
            return subprocess.run(
                comando,
                cwd=tmp_path,
                env=entorno,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=TIMEOUT_SEGUNDOS,
                stdin=subprocess.DEVNULL,
            )
        except subprocess.TimeoutExpired as error:
            pytest.fail(f"El proceso no terminó en {TIMEOUT_SEGUNDOS} s: {error.cmd[:3]}")

    return _ejecutar


def salida(resultado):
    return resultado.stdout + resultado.stderr


@pytest.mark.parametrize("variables", [{"APP_ENV": "development"}, {}])
def test_development_sin_secretos_importa_la_aplicacion(ejecutar, variables):
    resultado = ejecutar(IMPORTAR, **variables)

    assert resultado.returncode == 0, resultado.stderr


def test_development_con_clave_importa_sin_imprimirla(ejecutar):
    resultado = ejecutar(IMPORTAR, APP_ENV="development", SECRET_KEY=SECRET)

    assert resultado.returncode == 0, resultado.stderr
    assert SECRET not in salida(resultado)


@pytest.mark.parametrize("comando", [IMPORTAR, UVICORN], ids=["importar", "uvicorn"])
@pytest.mark.parametrize("clave", [{}, {"SECRET_KEY": ""}, {"SECRET_KEY": "   "}])
def test_production_sin_secret_key_falla(ejecutar, comando, clave):
    resultado = ejecutar(comando, APP_ENV="production", **clave)

    assert resultado.returncode != 0
    assert "SECRET_KEY" in resultado.stderr
    assert "ConfigurationError" in resultado.stderr


@pytest.mark.parametrize("comando", [IMPORTAR, UVICORN], ids=["importar", "uvicorn"])
def test_perfil_desconocido_falla_nombrando_app_env(ejecutar, comando):
    resultado = ejecutar(comando, APP_ENV="Perfil-Raro-QZ7", SECRET_KEY=SECRET)

    assert resultado.returncode != 0
    assert "APP_ENV" in resultado.stderr
    for perfil in ("development", "test", "production"):
        assert perfil in resultado.stderr
    assert "Perfil-Raro-QZ7" not in salida(resultado)
    assert SECRET not in salida(resultado)


@pytest.mark.parametrize("comando", [IMPORTAR, UVICORN], ids=["importar", "uvicorn"])
def test_production_con_otra_clave_valida_no_revela_valores(ejecutar, comando):
    resultado = ejecutar(comando, APP_ENV="production", APP_NAME="Nombre-QZ7", SECRET_KEY=" ")

    assert resultado.returncode != 0
    assert "SECRET_KEY" in resultado.stderr
    assert "Nombre-QZ7" not in salida(resultado)


def test_production_con_clave_valida_importa_sin_imprimirla(ejecutar):
    resultado = ejecutar(IMPORTAR, APP_ENV="production", SECRET_KEY=SECRET, DATABASE_URL=DB_URL)

    assert resultado.returncode == 0, resultado.stderr
    assert SECRET not in salida(resultado)
    assert DB_PASSWORD not in salida(resultado)


@pytest.mark.parametrize("perfil", ["development", "test"])
def test_sin_database_url_importa_la_aplicacion_fuera_de_production(ejecutar, perfil):
    resultado = ejecutar(IMPORTAR, APP_ENV=perfil)

    assert resultado.returncode == 0, resultado.stderr


@pytest.mark.parametrize("comando", [IMPORTAR, UVICORN], ids=["importar", "uvicorn"])
@pytest.mark.parametrize("url", [{}, {"DATABASE_URL": ""}, {"DATABASE_URL": "   "}])
def test_production_sin_database_url_falla(ejecutar, comando, url):
    resultado = ejecutar(comando, APP_ENV="production", SECRET_KEY=SECRET, **url)

    assert resultado.returncode != 0
    assert "ConfigurationError" in resultado.stderr
    assert "DATABASE_URL" in resultado.stderr
    assert SECRET not in salida(resultado)


@pytest.mark.parametrize("comando", [IMPORTAR, UVICORN], ids=["importar", "uvicorn"])
def test_production_sin_ambas_nombra_solo_secret_key(ejecutar, comando):
    resultado = ejecutar(comando, APP_ENV="production")

    assert resultado.returncode != 0
    assert "SECRET_KEY" in resultado.stderr
    assert "DATABASE_URL" not in resultado.stderr


@pytest.mark.parametrize("comando", [IMPORTAR, UVICORN], ids=["importar", "uvicorn"])
def test_error_de_arranque_no_revela_database_url(ejecutar, comando):
    resultado = ejecutar(comando, APP_ENV="production", DATABASE_URL=DB_URL)

    assert resultado.returncode != 0
    assert "SECRET_KEY" in resultado.stderr
    assert DB_URL not in salida(resultado)
    assert DB_PASSWORD not in salida(resultado)
