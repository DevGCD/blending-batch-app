import dataclasses
import os

import pytest

from app.config import (
    ENV_VARIABLE_NAMES,
    SECRET_VARIABLE_NAMES,
    ConfigurationError,
    Profile,
    load_settings,
)

DEFAULT_APP_NAME = "App_Web Blending"
SECRET = "clave-ficticia-T04-9f3k2"  # Valor ficticio, no vacío y reconocible.
# URL ficticia con credenciales reconocibles; no apunta a ningún servidor.
DB_PASSWORD = "clave-bd-ficticia-7q2w"
DB_URL = f"postgresql+psycopg://usuario_ficticio:{DB_PASSWORD}@host.invalid:5432/base_ficticia"
PRODUCTION_VARIABLES = {"SECRET_KEY": SECRET, "DATABASE_URL": DB_URL}


# --- Perfil -----------------------------------------------------------------------------------


def test_sin_app_env_se_usa_development():
    settings = load_settings({})

    assert settings.app_env is Profile.DEVELOPMENT


@pytest.mark.parametrize(
    ("valor", "perfil"),
    [
        ("development", Profile.DEVELOPMENT),
        ("test", Profile.TEST),
        ("production", Profile.PRODUCTION),
    ],
)
def test_perfiles_validos(valor, perfil):
    settings = load_settings({"APP_ENV": valor, **PRODUCTION_VARIABLES})

    assert settings.app_env is perfil


@pytest.mark.parametrize(
    ("valor", "perfil"),
    [
        ("Production", Profile.PRODUCTION),
        (" production ", Profile.PRODUCTION),
        ("\tPRODUCTION\n", Profile.PRODUCTION),
        ("TEST", Profile.TEST),
        ("  Development ", Profile.DEVELOPMENT),
    ],
)
def test_app_env_se_normaliza_sin_espacios_ni_mayusculas(valor, perfil):
    settings = load_settings({"APP_ENV": valor, **PRODUCTION_VARIABLES})

    assert settings.app_env is perfil


@pytest.mark.parametrize("valor", ["staging", "prod", "dev", "", "   "])
def test_perfil_desconocido_se_rechaza_y_lista_los_validos(valor):
    with pytest.raises(ConfigurationError) as excinfo:
        load_settings({"APP_ENV": valor})

    mensaje = str(excinfo.value)
    assert "APP_ENV" in mensaje
    for perfil in ("development", "test", "production"):
        assert perfil in mensaje
    assert excinfo.value.variables == ("APP_ENV",)


# --- APP_NAME ---------------------------------------------------------------------------------


@pytest.mark.parametrize("entorno", [{}, {"APP_NAME": ""}, {"APP_NAME": "   "}])
def test_app_name_ausente_o_en_blanco_usa_el_valor_aprobado(entorno):
    settings = load_settings(entorno)

    assert settings.app_name == DEFAULT_APP_NAME


def test_app_name_definido_se_respeta():
    settings = load_settings({"APP_NAME": "Otra Aplicacion"})

    assert settings.app_name == "Otra Aplicacion"


# --- SECRET_KEY -------------------------------------------------------------------------------


@pytest.mark.parametrize("entorno", [{}, {"SECRET_KEY": ""}, {"SECRET_KEY": "   "}])
@pytest.mark.parametrize("perfil", ["Production", "production"])
def test_production_sin_secret_key_falla_nombrando_la_variable(perfil, entorno):
    with pytest.raises(ConfigurationError) as excinfo:
        load_settings({"APP_ENV": perfil, **entorno})

    assert "SECRET_KEY" in str(excinfo.value)
    assert excinfo.value.variables == ("SECRET_KEY",)


def test_production_con_secret_key_la_conserva():
    settings = load_settings({"APP_ENV": "production", **PRODUCTION_VARIABLES})

    assert settings.secret_key == SECRET


@pytest.mark.parametrize("perfil", ["development", "test"])
@pytest.mark.parametrize("entorno", [{}, {"SECRET_KEY": ""}, {"SECRET_KEY": "   "}])
def test_fuera_de_production_secret_key_ausente_queda_sin_definir(perfil, entorno):
    settings = load_settings({"APP_ENV": perfil, **entorno})

    assert settings.secret_key is None


@pytest.mark.parametrize("perfil", ["development", "test"])
def test_fuera_de_production_secret_key_definida_se_conserva(perfil):
    settings = load_settings({"APP_ENV": perfil, "SECRET_KEY": SECRET})

    assert settings.secret_key == SECRET


# --- DATABASE_URL -----------------------------------------------------------------------------

AUSENTE_O_EN_BLANCO = [{}, {"DATABASE_URL": ""}, {"DATABASE_URL": "   "}]


@pytest.mark.parametrize("entorno", AUSENTE_O_EN_BLANCO)
def test_production_sin_database_url_falla_nombrando_la_variable(entorno):
    with pytest.raises(ConfigurationError) as excinfo:
        load_settings({"APP_ENV": "production", "SECRET_KEY": SECRET, **entorno})

    assert "DATABASE_URL" in str(excinfo.value)
    assert "SECRET_KEY" not in str(excinfo.value)
    assert SECRET not in str(excinfo.value)
    assert excinfo.value.variables == ("DATABASE_URL",)


def test_production_sin_ambas_informa_primero_secret_key():
    with pytest.raises(ConfigurationError) as excinfo:
        load_settings({"APP_ENV": "production"})

    assert "DATABASE_URL" not in str(excinfo.value)
    assert excinfo.value.variables == ("SECRET_KEY",)


@pytest.mark.parametrize("perfil", ["development", "test"])
@pytest.mark.parametrize("entorno", AUSENTE_O_EN_BLANCO)
def test_fuera_de_production_database_url_es_opcional(perfil, entorno):
    settings = load_settings({"APP_ENV": perfil, **entorno})

    assert settings.database_url is None


@pytest.mark.parametrize("perfil", ["development", "test", "production"])
def test_database_url_definida_se_conserva_sin_aparecer_en_repr(perfil):
    settings = load_settings({"APP_ENV": perfil, **PRODUCTION_VARIABLES})

    assert settings.database_url == DB_URL
    for texto in (repr(settings), str(settings)):
        assert DB_URL not in texto
        assert DB_PASSWORD not in texto


def test_el_formato_de_database_url_no_se_valida_al_arrancar():
    settings = load_settings({"DATABASE_URL": "esto-no-es-una-url"})

    assert settings.database_url == "esto-no-es-una-url"


@pytest.mark.parametrize(
    "entorno",
    [
        {"APP_ENV": "production", "DATABASE_URL": DB_URL},
        {"APP_ENV": "Valor-Raro-QZ7", "DATABASE_URL": DB_URL},
    ],
)
def test_los_errores_y_registros_no_revelan_database_url(entorno, caplog):
    caplog.set_level("DEBUG")

    with pytest.raises(ConfigurationError) as excinfo:
        load_settings(entorno)

    for texto in (str(excinfo.value), repr(excinfo.value), caplog.text):
        assert DB_URL not in texto
        assert DB_PASSWORD not in texto


def test_test_database_url_no_forma_parte_de_la_configuracion():
    settings = load_settings({"TEST_DATABASE_URL": DB_URL})

    assert settings.database_url is None
    assert "TEST_DATABASE_URL" not in ENV_VARIABLE_NAMES


# --- Settings y secretos ----------------------------------------------------------------------


def test_settings_es_inmutable():
    settings = load_settings({})

    with pytest.raises(dataclasses.FrozenInstanceError):
        settings.app_name = "Otro"
    with pytest.raises(dataclasses.FrozenInstanceError):
        settings.secret_key = SECRET


def test_repr_no_incluye_la_clave_secreta():
    settings = load_settings({"APP_ENV": "production", **PRODUCTION_VARIABLES})

    assert SECRET not in repr(settings)
    assert SECRET not in str(settings)
    assert "app_name" in repr(settings)


def test_los_errores_no_revelan_valores_recibidos():
    valor_raro = "Entorno-Raro-QZ7"
    with pytest.raises(ConfigurationError) as excinfo:
        load_settings({"APP_ENV": valor_raro, "SECRET_KEY": SECRET, "APP_NAME": "Nombre-QZ7"})

    mensaje = str(excinfo.value)
    assert valor_raro not in mensaje
    assert SECRET not in mensaje
    assert "Nombre-QZ7" not in mensaje


def test_error_de_secret_key_no_revela_otros_valores():
    with pytest.raises(ConfigurationError) as excinfo:
        load_settings({"APP_ENV": "production", "APP_NAME": "Nombre-QZ7", "SECRET_KEY": "  "})

    assert "Nombre-QZ7" not in str(excinfo.value)
    assert repr(excinfo.value).count("Nombre-QZ7") == 0


# --- Aislamiento del entorno ------------------------------------------------------------------


def test_environ_explicito_no_se_mezcla_con_os_environ(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("APP_NAME", "Nombre-del-sistema")
    monkeypatch.setenv("SECRET_KEY", SECRET)

    settings = load_settings({})

    assert settings.app_env is Profile.DEVELOPMENT
    assert settings.app_name == DEFAULT_APP_NAME
    assert settings.secret_key is None


def test_sin_environ_se_usa_os_environ(monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("APP_NAME", "Nombre-del-sistema")
    monkeypatch.setenv("SECRET_KEY", SECRET)

    settings = load_settings()

    assert settings.app_env is Profile.TEST
    assert settings.app_name == "Nombre-del-sistema"
    assert settings.secret_key == SECRET


def test_load_settings_no_modifica_el_entorno_ni_el_diccionario_recibido():
    entorno = {"APP_ENV": "production", **PRODUCTION_VARIABLES}
    copia = dict(entorno)
    antes = dict(os.environ)

    load_settings(entorno)

    assert entorno == copia
    assert dict(os.environ) == antes


# --- Constantes -------------------------------------------------------------------------------


def test_nombres_de_variables():
    assert ENV_VARIABLE_NAMES == ("APP_ENV", "APP_NAME", "SECRET_KEY", "DATABASE_URL")
    assert SECRET_VARIABLE_NAMES == ("SECRET_KEY", "DATABASE_URL")
    assert set(SECRET_VARIABLE_NAMES) <= set(ENV_VARIABLE_NAMES)


# --- Lectura de .env --------------------------------------------------------------------------

ARCHIVO = "APP_NAME=Nombre-desde-archivo\nSECRET_KEY=" + SECRET + "-archivo\n"


def escribir_env(carpeta, contenido=ARCHIVO, nombre=".env"):
    ruta = carpeta / nombre
    ruta.write_text(contenido, encoding="utf-8")
    return ruta


@pytest.mark.parametrize("perfil", ["development", "test"])
def test_en_development_y_test_se_lee_el_archivo(perfil, tmp_path):
    ruta = escribir_env(tmp_path)

    settings = load_settings({"APP_ENV": perfil}, env_file=ruta)

    assert settings.app_name == "Nombre-desde-archivo"
    assert settings.secret_key == SECRET + "-archivo"


@pytest.mark.parametrize("entorno", [{}, {"APP_ENV": "development"}, {"APP_ENV": "test"}])
def test_archivo_ausente_no_es_un_error(entorno, tmp_path):
    settings = load_settings(entorno, env_file=tmp_path / "no-existe.env")

    assert settings.app_name == DEFAULT_APP_NAME
    assert settings.secret_key is None


def test_env_file_none_no_lee_ningun_archivo(tmp_path):
    escribir_env(tmp_path)

    settings = load_settings({}, env_file=None)

    assert settings.secret_key is None


def test_una_carpeta_con_el_nombre_del_archivo_se_ignora(tmp_path):
    carpeta = tmp_path / ".env"
    carpeta.mkdir()

    settings = load_settings({}, env_file=carpeta)

    assert settings.secret_key is None


def test_en_production_el_archivo_no_se_lee(tmp_path, monkeypatch):
    ruta = escribir_env(tmp_path)
    lecturas = []
    import app.config

    original = app.config.dotenv_values

    def espia(*args, **kwargs):
        lecturas.append(args)
        return original(*args, **kwargs)

    monkeypatch.setattr(app.config, "dotenv_values", espia)

    with pytest.raises(ConfigurationError) as excinfo:
        load_settings({"APP_ENV": "production"}, env_file=ruta)

    assert excinfo.value.variables == ("SECRET_KEY",)
    assert lecturas == []


def test_en_production_el_valor_viene_solo_del_entorno(tmp_path):
    ruta = escribir_env(tmp_path)

    settings = load_settings({"APP_ENV": "production", **PRODUCTION_VARIABLES}, env_file=ruta)

    assert settings.secret_key == SECRET
    assert settings.app_name == DEFAULT_APP_NAME


@pytest.mark.parametrize("perfil", ["development", "test"])
def test_el_entorno_real_prevalece_sobre_el_archivo(perfil, tmp_path):
    ruta = escribir_env(tmp_path)

    settings = load_settings(
        {"APP_ENV": perfil, "APP_NAME": "Nombre-del-entorno", "SECRET_KEY": SECRET},
        env_file=ruta,
    )

    assert settings.app_name == "Nombre-del-entorno"
    assert settings.secret_key == SECRET


def test_variable_vacia_del_entorno_prevalece_sobre_el_archivo(tmp_path):
    """Una variable real presente pero vacía sigue siendo la real: no se rellena desde el archivo."""
    ruta = escribir_env(tmp_path)

    settings = load_settings({"APP_NAME": "", "SECRET_KEY": "  "}, env_file=ruta)

    assert settings.app_name == DEFAULT_APP_NAME
    assert settings.secret_key is None


def test_variable_vacia_en_el_archivo_cuenta_como_sin_definir(tmp_path):
    ruta = escribir_env(tmp_path, "APP_NAME=\nSECRET_KEY=   \n")

    settings = load_settings({}, env_file=ruta)

    assert settings.app_name == DEFAULT_APP_NAME
    assert settings.secret_key is None


def test_variable_ausente_del_entorno_se_completa_desde_el_archivo(tmp_path):
    ruta = escribir_env(tmp_path)

    settings = load_settings({"SECRET_KEY": SECRET}, env_file=ruta)

    assert settings.app_name == "Nombre-desde-archivo"
    assert settings.secret_key == SECRET


@pytest.mark.parametrize("valor_real", [None, "development", "test"])
def test_app_env_del_archivo_se_descarta(valor_real, tmp_path):
    ruta = escribir_env(tmp_path, "APP_ENV=production\nAPP_NAME=Nombre-desde-archivo\n")
    entorno = {} if valor_real is None else {"APP_ENV": valor_real}

    settings = load_settings(entorno, env_file=ruta)

    assert settings.app_env is Profile(valor_real or "development")
    assert settings.app_name == "Nombre-desde-archivo"


def test_app_env_invalido_solo_en_el_archivo_no_produce_error(tmp_path):
    ruta = escribir_env(tmp_path, "APP_ENV=staging\n")

    settings = load_settings({}, env_file=ruta)

    assert settings.app_env is Profile.DEVELOPMENT


def test_el_perfil_se_decide_antes_de_leer_el_archivo(tmp_path):
    ruta = escribir_env(tmp_path, "APP_ENV=development\nSECRET_KEY=" + SECRET + "\n")

    with pytest.raises(ConfigurationError):
        load_settings({"APP_ENV": "production"}, env_file=ruta)


def test_lineas_sin_valor_o_no_interpretables_se_ignoran(tmp_path):
    ruta = escribir_env(
        tmp_path,
        "SOLO_CLAVE\n"
        "linea sin igual valida\n"
        "=sin-clave\n"
        '$OTRA="sin cerrar\n'
        "# comentario\n"
        "\n"
        "APP_NAME=Nombre-desde-archivo\n",
    )

    settings = load_settings({}, env_file=ruta)

    assert settings.app_name == "Nombre-desde-archivo"
    assert settings.secret_key is None


def test_clave_sin_valor_se_ignora_sin_error(tmp_path):
    ruta = escribir_env(tmp_path, "SECRET_KEY\n")

    settings = load_settings({"APP_ENV": "test"}, env_file=ruta)

    assert settings.secret_key is None


def test_la_interpolacion_no_se_aplica_y_el_texto_queda_literal(tmp_path, monkeypatch):
    ruta = escribir_env(tmp_path, "SECRET_KEY=${VARIABLE_DE_PRUEBA}\n")
    monkeypatch.setenv("VARIABLE_DE_PRUEBA", "valor-de-os-environ")

    settings = load_settings({"VARIABLE_DE_PRUEBA": "valor-del-environ-explicito"}, env_file=ruta)

    assert settings.secret_key == "${VARIABLE_DE_PRUEBA}"


def test_os_environ_no_se_incorpora_con_environ_explicito(tmp_path, monkeypatch):
    ruta = escribir_env(tmp_path, "APP_NAME=Nombre-desde-archivo\n")
    monkeypatch.setenv("APP_NAME", "Nombre-de-os-environ")
    monkeypatch.setenv("SECRET_KEY", SECRET)

    settings = load_settings({"APP_ENV": "development"}, env_file=ruta)

    assert settings.app_name == "Nombre-desde-archivo"
    assert settings.secret_key is None


def test_sin_environ_gana_os_environ_sobre_el_archivo(tmp_path, monkeypatch):
    ruta = escribir_env(tmp_path)
    monkeypatch.setenv("APP_NAME", "Nombre-de-os-environ")

    settings = load_settings(env_file=ruta)

    assert settings.app_name == "Nombre-de-os-environ"
    assert settings.secret_key == SECRET + "-archivo"


def test_la_ruta_por_defecto_es_env_en_el_directorio_de_trabajo(tmp_path, monkeypatch):
    otra = tmp_path / "otra"
    otra.mkdir()
    escribir_env(tmp_path, "SECRET_KEY=" + SECRET + "-cwd\n")
    escribir_env(otra, "SECRET_KEY=" + SECRET + "-otra\n")

    assert load_settings({}).secret_key == SECRET + "-cwd"

    monkeypatch.chdir(otra)
    assert load_settings({}).secret_key == SECRET + "-otra"


def test_sin_archivo_en_el_directorio_de_trabajo_no_se_busca_en_otro_sitio(tmp_path):
    assert not (tmp_path / ".env").exists()

    settings = load_settings({})

    assert settings.secret_key is None
    assert settings.app_name == DEFAULT_APP_NAME


def test_la_lectura_del_archivo_no_modifica_el_entorno_global(tmp_path):
    ruta = escribir_env(tmp_path, ARCHIVO + "VARIABLE_DE_PRUEBA=valor\n")
    antes = dict(os.environ)
    entorno = {"APP_ENV": "test"}

    load_settings(entorno, env_file=ruta)
    load_settings(env_file=ruta)

    assert dict(os.environ) == antes
    assert "VARIABLE_DE_PRUEBA" not in os.environ
    assert entorno == {"APP_ENV": "test"}
    assert "SECRET_KEY" not in os.environ


def test_los_errores_con_archivo_no_revelan_sus_valores(tmp_path):
    ruta = escribir_env(tmp_path, "SECRET_KEY=" + SECRET + "\nAPP_NAME=Nombre-QZ7\n")

    with pytest.raises(ConfigurationError) as excinfo:
        load_settings({"APP_ENV": "Valor-Raro-QZ7"}, env_file=ruta)

    mensaje = str(excinfo.value)
    assert SECRET not in mensaje
    assert "Nombre-QZ7" not in mensaje
    assert "Valor-Raro-QZ7" not in mensaje


def test_repr_no_incluye_la_clave_leida_del_archivo(tmp_path):
    ruta = escribir_env(tmp_path)

    settings = load_settings({}, env_file=ruta)

    assert SECRET not in repr(settings)


@pytest.mark.parametrize("perfil", ["development", "test"])
def test_database_url_se_completa_desde_el_archivo(perfil, tmp_path):
    ruta = escribir_env(tmp_path, f"DATABASE_URL={DB_URL}\n")

    settings = load_settings({"APP_ENV": perfil}, env_file=ruta)

    assert settings.database_url == DB_URL
    assert DB_PASSWORD not in repr(settings)


def test_database_url_del_entorno_prevalece_sobre_el_archivo(tmp_path):
    ruta = escribir_env(tmp_path, "DATABASE_URL=url-del-archivo\n")

    settings = load_settings({"DATABASE_URL": DB_URL}, env_file=ruta)

    assert settings.database_url == DB_URL


def test_test_database_url_del_archivo_no_sustituye_a_database_url(tmp_path):
    ruta = escribir_env(tmp_path, f"TEST_DATABASE_URL={DB_URL}\n")

    settings = load_settings({}, env_file=ruta)

    assert settings.database_url is None


def test_en_production_database_url_no_se_toma_del_archivo(tmp_path):
    ruta = escribir_env(tmp_path, f"DATABASE_URL={DB_URL}\n")

    with pytest.raises(ConfigurationError) as excinfo:
        load_settings({"APP_ENV": "production", "SECRET_KEY": SECRET}, env_file=ruta)

    assert excinfo.value.variables == ("DATABASE_URL",)
    assert DB_PASSWORD not in str(excinfo.value)
