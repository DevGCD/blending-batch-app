"""Fixtures compartidos de aislamiento para las pruebas."""

import importlib
import os
import sys
from pathlib import Path

import pytest

from tests.support.database_settings import capture_database_settings
from tests.support.temp_database import temporary_database, upgrade

REPO_ROOT = Path(__file__).resolve().parent.parent

# Variables de configuración de la aplicación que una prueba no debe heredar del entorno real.
APP_VARIABLES = ("APP_ENV", "APP_NAME", "SECRET_KEY", "DATABASE_URL", "TEST_DATABASE_URL")

# Variables imprescindibles para que Python arranque en un subproceso en Windows.
_SYSTEM_VARIABLES = ("SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "TEMP", "TMP")

_MISSING = object()

_DATABASE_SETTINGS = pytest.StashKey()


def pytest_configure(config):
    """Captura la configuración de pruebas antes de que ninguna fixture aísle el entorno."""
    config.addinivalue_line("markers", "database: necesita PostgreSQL; crea y elimina bases.")
    config.stash[_DATABASE_SETTINGS] = capture_database_settings(os.environ, REPO_ROOT / ".env")


@pytest.fixture(scope="session")
def database_settings(pytestconfig):
    return pytestconfig.stash[_DATABASE_SETTINGS]


@pytest.fixture
def temporary_db(database_settings):
    """Base temporal propia y migrada. Sin base disponible da error, nunca omisión."""
    with temporary_database(database_settings, prepare=upgrade) as database:
        yield database


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch, tmp_path):
    """Quita las variables de la aplicación y trabaja en un directorio temporal.

    Así ningún ``.env`` del repositorio ni variable del entorno real interviene en la prueba.
    ``monkeypatch`` restaura el entorno y el directorio de trabajo al terminar.
    """
    for name in APP_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def import_app_main():
    """Devuelve una función que importa ``app.main`` desde cero.

    Al terminar la prueba restaura el estado previo de ``sys.modules`` y del atributo ``main`` del
    paquete ``app`` (que la importación establece), para que ``from app import main`` no devuelva
    una aplicación de otra prueba.
    """
    package = importlib.import_module("app")
    previous = sys.modules.get("app.main")
    previous_attribute = getattr(package, "main", _MISSING)

    def _import():
        sys.modules.pop("app.main", None)
        return importlib.import_module("app.main")

    yield _import

    if previous is None:
        sys.modules.pop("app.main", None)
    else:
        sys.modules["app.main"] = previous
    if previous_attribute is _MISSING:
        if hasattr(package, "main"):
            delattr(package, "main")
    else:
        package.main = previous_attribute


@pytest.fixture
def subprocess_env():
    """Devuelve una función que construye un entorno mínimo para subprocesos.

    Contiene solo las variables del sistema imprescindibles, ``PYTHONPATH`` apuntando a la raíz del
    repositorio y las variables extra indicadas. No hereda ninguna variable de la aplicación.
    """

    def _build(**extra):
        env = {name: os.environ[name] for name in _SYSTEM_VARIABLES if name in os.environ}
        env["PYTHONPATH"] = str(REPO_ROOT)
        env.update(extra)
        return env

    return _build
