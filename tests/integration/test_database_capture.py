"""Captura de la configuración en un proceso de pytest aparte.

Se copia ``tests/conftest.py`` y ``tests/support`` a un directorio temporal, que actúa como raíz:
así la prueba controla su ``.env`` y nunca lee el real. No necesita PostgreSQL.
"""

import shutil
import socket
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
PASSWORD = "clave-bd-ficticia-T06-6w1c"


@pytest.fixture
def proyecto(tmp_path, subprocess_env):
    root = tmp_path / "proyecto"
    shutil.copytree(REPO_ROOT / "tests" / "support", root / "tests" / "support")
    shutil.copy(REPO_ROOT / "tests" / "conftest.py", root / "tests" / "conftest.py")
    (root / "pytest.ini").write_text("[pytest]\ntestpaths = tests\npythonpath = .\n", "utf-8")

    def ejecutar(prueba, **variables):
        (root / "tests" / "test_probe.py").write_text(prueba, encoding="utf-8")
        env = subprocess_env(PYTHONIOENCODING="utf-8", **variables)
        env["PYTHONPATH"] = f"{root}{';' if sys.platform == 'win32' else ':'}{REPO_ROOT}"
        return subprocess.run(
            [sys.executable, "-m", "pytest", "-p", "no:cacheprovider"],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            stdin=subprocess.DEVNULL,
        )

    ejecutar.root = root
    return ejecutar


def test_la_url_del_entorno_sobrevive_al_aislamiento(proyecto):
    url = f"postgresql+psycopg://u:{PASSWORD}@host.invalid/postgres"
    prueba = f"""
import os

def test_probe(database_settings):
    assert "TEST_DATABASE_URL" not in os.environ
    assert database_settings.url == {url!r}
"""

    resultado = proyecto(prueba, TEST_DATABASE_URL=url)

    assert resultado.returncode == 0, resultado.stdout


def test_en_production_no_se_lee_env_ni_se_conecta(proyecto):
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen(5)
        port = server.getsockname()[1]
        (proyecto.root / ".env").write_text(
            f"TEST_DATABASE_URL=postgresql+psycopg://u:{PASSWORD}@127.0.0.1:{port}/postgres\n",
            encoding="utf-8",
        )

        resultado = proyecto("def test_probe(temporary_db):\n    pass\n", APP_ENV="production")

        server.settimeout(0.5)
        with pytest.raises(TimeoutError):
            server.accept()  # Nadie intentó conectarse.

    assert resultado.returncode == 1, resultado.stdout
    assert "1 error" in resultado.stdout
    assert "APP_ENV=production" in resultado.stdout
    assert PASSWORD not in resultado.stdout + resultado.stderr


@pytest.mark.parametrize("caso", ["sin_url", "inaccesible", "mal_formada"])
def test_sin_base_hay_error_y_no_omision_ni_credenciales(proyecto, caso):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    variables = {
        "sin_url": {},
        "inaccesible": {
            "TEST_DATABASE_URL": f"postgresql+psycopg://u:{PASSWORD}@127.0.0.1:{port}/postgres"
        },
        "mal_formada": {"TEST_DATABASE_URL": f"postgresql+psycopg://u:{PASSWORD}@host:x/db"},
    }[caso]

    resultado = proyecto("def test_probe(temporary_db):\n    pass\n", **variables)

    salida = resultado.stdout + resultado.stderr
    assert resultado.returncode == 1, salida
    assert "1 error" in resultado.stdout
    assert "passed" not in resultado.stdout and "skipped" not in resultado.stdout
    assert "TEST_DATABASE_URL" in salida
    assert PASSWORD not in salida
