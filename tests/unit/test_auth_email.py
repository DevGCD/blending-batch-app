"""Normalización y sintaxis del correo (spec F0-04, criterios 2, 4, 26, 27, 28 y 30)."""

import socket
import traceback

import pytest

from app.modules.auth.domain.email import normalize_email
from app.modules.auth.domain.errors import InvalidEmail

NBSP = "\u00a0"
KELVIN = "\u212a"


def rechazado(texto):
    with pytest.raises(InvalidEmail):
        normalize_email(texto)


@pytest.mark.parametrize(
    ("escrito", "guardado"),
    [
        ("ana@empresa.com", "ana@empresa.com"),
        ("  Ana@Empresa.com ", "ana@empresa.com"),
        ("  Ana+X@Empresa.com ", "ana+x@empresa.com"),
        ("  Ana.Lopez+Blending@Sub.Empresa.com ", "ana.lopez+blending@sub.empresa.com"),
        ("ana@otra-empresa.org", "ana@otra-empresa.org"),
        ("  ana@empresa.com  ", "ana@empresa.com"),
        ("\t\r\n\x0b\x0cana@empresa.com\t\r\n\x0b\x0c", "ana@empresa.com"),
        ("ana@empresa.123", "ana@empresa.123"),  # PL-2
        ("ana_p-1@empresa.com", "ana_p-1@empresa.com"),
        ("!#$%&'*+/=?^_`{|}~-@empresa.com", "!#$%&'*+/=?^_`{|}~-@empresa.com"),
        # No restringe el dominio, y cuatro etiquetas no son IP si alguna no es numérica.
        ("ana@empresa.local", "ana@empresa.local"),
        ("ana@192.168.0.com", "ana@192.168.0.com"),
        ("ana@1.2.3", "ana@1.2.3"),
    ],
)
def test_se_acepta_y_se_normaliza(escrito, guardado):
    assert normalize_email(escrito) == guardado


def test_normalizar_no_quita_puntos_ni_la_parte_tras_el_mas():
    assert normalize_email("a.na+x@empresa.com") != normalize_email("ana@empresa.com")


@pytest.mark.parametrize(
    "texto",
    [
        # vacío o solo espacios
        "",
        "   ",
        # arrobas, parte local y dominio
        "ana",
        "ana@",
        "@empresa.com",
        "ana@@empresa.com",
        "ana@x@empresa.com",
        # espacios y saltos interiores
        "ana empresa@x.com",
        "ana@empresa .com",
        "ana\n@empresa.com",
        "ana@empre\nsa.com",
        "ana\r\nlopez@empresa.com",
        "ana\t@empresa.com",
        # caracteres de control que no son espacios que se recorten
        "\x1cana@empresa.com",
        "ana@empresa.com\x00",
        # puntos de la parte local
        ".ana@empresa.com",
        "ana.@empresa.com",
        "ana..lopez@empresa.com",
        # etiquetas del dominio
        "ana@empresa..com",
        "ana@empresa.com.",
        "ana@.empresa.com",
        "ana@-empresa.com",
        "ana@empresa-.com",
        "ana@empresa_x.com",
        # nombre visible o dos direcciones
        "Ana López <ana@empresa.com>",
        "Ana López <ana@empresa.com>",
        "<ana@empresa.com>",
        "ana@empresa.com, luis@empresa.com",
        "ana@empresa.com;luis@empresa.com",
    ],
)
def test_se_rechaza_la_sintaxis_no_valida(texto):
    rechazado(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "ana@localhost",
        '"ana lopez"@empresa.com',
        '"ana"@empresa.com',
        "ana@[192.168.0.1]",
        "ana@192.168.0.1",
        "ana@999.999.999.999",
    ],
)
def test_se_rechazan_una_sola_etiqueta_comillas_y_direcciones_ip(texto):
    rechazado(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "análisis@empresa.com",
        "ana@españa.com",
        NBSP + "ana@empresa.com",
        "ana@empresa.com" + NBSP,
        KELVIN + "ana@empresa.com",
        "ana@empresa.com\u2028",
    ],
)
def test_se_rechaza_cualquier_caracter_no_ascii(texto):
    rechazado(texto)


def test_los_casos_no_ascii_serian_validos_si_se_normalizara_antes():
    # Sin esto, las pruebas anteriores no demostrarían el orden de D-13.
    assert (NBSP + "ana@empresa.com" + NBSP).strip() == "ana@empresa.com"
    assert (KELVIN + "ana@empresa.com").lower() == "kana@empresa.com"
    assert normalize_email("kana@empresa.com") == "kana@empresa.com"


@pytest.mark.parametrize("valor", [None, 1, b"ana@empresa.com"])
def test_se_rechaza_lo_que_no_es_texto(valor):
    rechazado(valor)


# Límites. Cada caso cumple todas las reglas salvo, como mucho, la que mide.


def correo(local, *etiquetas):
    return "a" * local + "@" + ".".join("b" * n for n in etiquetas)


@pytest.mark.parametrize("local", [1, 64])
def test_parte_local_hasta_64(local):
    texto = "a" * local + "@empresa.com"
    assert normalize_email(texto) == texto


def test_parte_local_de_65_se_rechaza():
    texto = "a" * 65 + "@empresa.com"
    assert len(texto) <= 254
    rechazado(texto)


@pytest.mark.parametrize(
    "plantilla", ["ana@{}.com", "ana@empresa.{}", "ana@{}.empresa.com"]
)
def test_etiqueta_de_63_se_acepta_y_de_64_se_rechaza(plantilla):
    valido = plantilla.format("b" * 63)
    largo = plantilla.format("b" * 64)
    assert len(largo) <= 254
    assert normalize_email(valido) == valido
    rechazado(largo)


def test_correo_de_254_se_acepta():
    texto = correo(64, 63, 63, 61)
    assert len(texto) == 254
    assert normalize_email(texto) == texto


def test_correo_de_255_se_rechaza_solo_por_el_total():
    texto = correo(64, 63, 63, 62)
    local, dominio = texto.split("@")
    assert len(texto) == 255
    assert len(local) == 64
    assert max(len(e) for e in dominio.split(".")) == 63
    rechazado(texto)


def test_el_total_se_mide_despues_de_normalizar():
    texto = correo(64, 63, 63, 61)
    escrito = "   " + texto.upper() + " \t\n"
    assert len(escrito) > 254
    assert normalize_email(escrito) == texto


def test_los_espacios_exteriores_no_cuentan_en_la_parte_local():
    assert normalize_email("   " + "A" * 64 + "@Empresa.com  ") == "a" * 64 + "@empresa.com"


# Privacidad y ausencia de red.


@pytest.mark.parametrize(
    "texto",
    ["secreto@localhost", "secreto@@empresa.com", "sécreto@empresa.com"],
)
def test_el_error_no_expone_el_correo_recibido(texto):
    with pytest.raises(InvalidEmail) as exc:
        normalize_email(texto)
    error = exc.value
    assert str(error) == InvalidEmail.message
    assert error.args == (InvalidEmail.message,)
    assert error.__cause__ is None
    assert error.__context__ is None
    salida = repr(error) + "".join(traceback.format_exception_only(error))
    assert "creto" not in salida
    assert "empresa" not in salida


def test_validar_no_abre_conexiones_ni_resuelve_nombres(monkeypatch):
    def prohibido(*args, **kwargs):
        raise AssertionError("la validación no debe usar la red")

    for nombre in ("socket", "create_connection", "getaddrinfo", "gethostbyname"):
        monkeypatch.setattr(socket, nombre, prohibido)

    assert normalize_email("ana@empresa.com") == "ana@empresa.com"
    rechazado("ana@localhost")
