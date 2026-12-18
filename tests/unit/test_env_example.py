"""Consistencia entre ``app/config.py`` y ``.env.example``.

La prueba lee únicamente ``.env.example`` (ruta fija al repositorio) y no lo carga en el entorno.
Comprueba la estructura esperada; la revisión del contenido sigue siendo manual y esta prueba no
garantiza detectar cualquier secreto posible.
"""

from pathlib import Path

from app.config import DEFAULT_APP_NAME, ENV_VARIABLE_NAMES, SECRET_VARIABLE_NAMES

EJEMPLO = Path(__file__).resolve().parents[2] / ".env.example"
# La leen solo las pruebas; no es configuración de la aplicación.
VARIABLES_SOLO_DE_PRUEBAS = ("TEST_DATABASE_URL",)


def leer_lineas():
    return EJEMPLO.read_text(encoding="utf-8").splitlines()


def asignaciones_activas():
    """Pares ``NOMBRE=valor`` de las líneas que no son comentarios."""
    pares = {}
    for linea in leer_lineas():
        if linea.strip() and not linea.lstrip().startswith("#") and "=" in linea:
            nombre, _, valor = linea.partition("=")
            pares[nombre.strip()] = valor.strip()
    return pares


def test_cada_variable_de_configuracion_figura_en_el_ejemplo():
    texto = "\n".join(leer_lineas())

    for nombre in ENV_VARIABLE_NAMES:
        assert nombre in texto, nombre


def test_app_env_figura_como_asignacion_comentada_con_nota():
    lineas = leer_lineas()
    indices = [i for i, linea in enumerate(lineas) if linea.lstrip("# ").startswith("APP_ENV=")]

    assert len(indices) == 1
    indice = indices[0]
    assert lineas[indice].lstrip().startswith("#")
    assert "APP_ENV" not in asignaciones_activas()
    nota = lineas[indice - 1]
    assert nota.lstrip().startswith("#")
    assert "entorno" in nota.lower()
    assert ".env" in nota


def test_las_demas_variables_tienen_asignaciones_activas():
    activas = asignaciones_activas()

    for nombre in ENV_VARIABLE_NAMES:
        if nombre != "APP_ENV":
            assert nombre in activas, nombre


def test_los_secretos_tienen_valor_vacio():
    activas = asignaciones_activas()

    for nombre in SECRET_VARIABLE_NAMES:
        assert activas[nombre] == "", nombre


def test_app_name_conserva_el_valor_aprobado():
    assert asignaciones_activas()["APP_NAME"] == "App_Web Blending"
    assert DEFAULT_APP_NAME == "App_Web Blending"


def test_no_hay_asignaciones_ajenas_a_la_configuracion():
    assert set(asignaciones_activas()) <= set(ENV_VARIABLE_NAMES + VARIABLES_SOLO_DE_PRUEBAS)


def test_la_variable_de_pruebas_figura_vacia_y_fuera_de_la_aplicacion():
    activas = asignaciones_activas()

    for nombre in VARIABLES_SOLO_DE_PRUEBAS:
        assert activas[nombre] == "", nombre
        assert nombre not in ENV_VARIABLE_NAMES, nombre
