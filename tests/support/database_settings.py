"""Captura, una sola vez por sesión de pytest, de la configuración de las pruebas con base.

Se ejecuta antes de que las fixtures aíslen el entorno. Solo usa
``TEST_DATABASE_URL``: nunca se sustituye por ``DATABASE_URL``.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

from app.config import ConfigurationError, Profile, load_settings

VARIABLE = "TEST_DATABASE_URL"


@dataclass(frozen=True)
class CapturedDatabaseSettings:
    url: str | None = field(repr=False)
    forbidden_reason: str | None = None  # Si no es None, no se toca ninguna base.


def capture_database_settings(
    environ: Mapping[str, str], env_file: Path
) -> CapturedDatabaseSettings:
    """El entorno prevalece sobre ``env_file``; un valor en blanco cuenta como ausente.

    Con ``APP_ENV=production`` (o un perfil inválido) no se abre ``env_file`` ni se toma la URL.
    """
    profile_only = {"APP_ENV": environ["APP_ENV"]} if "APP_ENV" in environ else {}
    try:
        # Mismas reglas de normalización del perfil que la aplicación, sin leer ningún archivo.
        profile = load_settings(
            {**profile_only, "SECRET_KEY": "-", "DATABASE_URL": "-"}, env_file=None
        ).app_env
    except ConfigurationError:
        return CapturedDatabaseSettings(url=None, forbidden_reason="APP_ENV no es válido")
    if profile is Profile.PRODUCTION:
        return CapturedDatabaseSettings(url=None, forbidden_reason="APP_ENV=production")

    url = environ.get(VARIABLE)
    if (url is None or not url.strip()) and env_file.is_file():
        url = dotenv_values(env_file, interpolate=False).get(VARIABLE)
    if url is not None and not url.strip():
        url = None
    return CapturedDatabaseSettings(url=url)
