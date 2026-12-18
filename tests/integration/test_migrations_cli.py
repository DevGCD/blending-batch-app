"""``python -m alembic`` en un proceso aparte, sin PostgreSQL disponible."""

import socket
import subprocess
import sys

import pytest

from tests.support.temp_database import ALEMBIC_INI

PASSWORD = "clave-bd-ficticia-T07-9r2t"


def closed_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def run_alembic(env, cwd):
    return subprocess.run(
        [sys.executable, "-m", "alembic", "-c", str(ALEMBIC_INI), "upgrade", "head"],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=60,
    )


@pytest.mark.parametrize("configurada", [False, True])
def test_el_comando_falla_sin_revelar_la_clave(subprocess_env, tmp_path, configurada):
    extra = {}
    if configurada:
        url = f"postgresql+psycopg://appweb_dev:{PASSWORD}@127.0.0.1:{closed_port()}/appweb_dev"
        extra["DATABASE_URL"] = url

    result = run_alembic(subprocess_env(**extra), tmp_path)

    output = result.stdout + result.stderr
    assert result.returncode != 0
    assert "DATABASE_URL" in output
    assert PASSWORD not in output
    assert "Running upgrade" not in output
