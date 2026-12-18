"""Configuración de la aplicación a partir de variables de entorno."""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from dotenv import dotenv_values

ENV_VARIABLE_NAMES = ("APP_ENV", "APP_NAME", "SECRET_KEY", "DATABASE_URL")
SECRET_VARIABLE_NAMES = ("SECRET_KEY", "DATABASE_URL")

DEFAULT_APP_NAME = "App_Web Blending"


class Profile(StrEnum):
    DEVELOPMENT = "development"
    TEST = "test"
    PRODUCTION = "production"


class ConfigurationError(Exception):
    """Configuración inválida. El mensaje solo nombra variables, nunca sus valores."""

    def __init__(self, message: str, variables: tuple[str, ...]):
        super().__init__(message)
        self.variables = variables


@dataclass(frozen=True)
class Settings:
    app_env: Profile
    app_name: str
    secret_key: str | None = field(repr=False)
    database_url: str | None = field(repr=False)  # Su formato se valida al usarla, no aquí.


def load_settings(
    environ: Mapping[str, str] | None = None,
    env_file: Path | None = Path(".env"),
) -> Settings:
    """Construye la configuración validada a partir de ``environ`` (por defecto ``os.environ``).

    El perfil se decide solo con ``environ``. Con ``development`` o ``test`` se completan los valores
    ausentes con los de ``env_file`` (por defecto ``.env`` en el directorio de trabajo), si existe;
    con ``production`` no se abre. El entorno real prevalece sobre el archivo, ``APP_ENV`` del archivo
    se descarta y no se modifica ``os.environ``.
    """
    real = dict(os.environ if environ is None else environ)

    profile = _read_profile(real.get("APP_ENV"))
    values = real
    if profile is not Profile.PRODUCTION:
        values = {**_read_env_file(env_file), **real}
    app_name = _non_blank(values.get("APP_NAME")) or DEFAULT_APP_NAME
    secret_key = _non_blank(values.get("SECRET_KEY"))
    database_url = _non_blank(values.get("DATABASE_URL"))

    if profile is Profile.PRODUCTION:
        _require("SECRET_KEY", secret_key, profile)
        _require("DATABASE_URL", database_url, profile)

    return Settings(
        app_env=profile,
        app_name=app_name,
        secret_key=secret_key,
        database_url=database_url,
    )


def _require(name: str, value: str | None, profile: Profile) -> None:
    if value is None:
        raise ConfigurationError(
            f"Configuración inválida: falta la variable obligatoria {name} "
            f"para el perfil {profile.value}.",
            (name,),
        )


def _non_blank(value: str | None) -> str | None:
    """Devuelve el valor tal cual, o ``None`` si falta, está vacío o solo tiene espacios."""
    if value is None or not value.strip():
        return None
    return value


def _read_profile(raw: str | None) -> Profile:
    if raw is None:
        return Profile.DEVELOPMENT
    try:
        return Profile(raw.strip().lower())
    except ValueError:
        valid = ", ".join(profile.value for profile in Profile)
        raise ConfigurationError(
            f"Configuración inválida: APP_ENV debe ser uno de: {valid}.",
            ("APP_ENV",),
        ) from None


def _read_env_file(env_file: Path | None) -> dict[str, str]:
    """Lee las variables conocidas de ``env_file`` sin interpolar ni tocar el entorno global.

    Se ignoran el archivo ausente, las líneas sin valor o no interpretables y ``APP_ENV``.
    """
    if env_file is None or not env_file.is_file():
        return {}
    parsed = dotenv_values(env_file, interpolate=False)
    return {
        name: value
        for name, value in parsed.items()
        if name in ENV_VARIABLE_NAMES and name != "APP_ENV" and value is not None
    }
