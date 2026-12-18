import pytest
from fastapi.testclient import TestClient


def test_health_devuelve_estado_y_nombre_de_la_aplicacion(import_app_main):
    client = TestClient(import_app_main().app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "application": "App_Web Blending"}


def test_app_name_personalizado_se_refleja_en_health_y_en_el_titulo(monkeypatch, import_app_main):
    monkeypatch.setenv("APP_NAME", "Nombre-de-prueba")
    modulo = import_app_main()

    respuesta = TestClient(modulo.app).get("/health")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok", "application": "Nombre-de-prueba"}
    assert modulo.app.title == "Nombre-de-prueba"


def test_titulo_por_defecto(import_app_main):
    assert import_app_main().app.title == "App_Web Blending"


def test_la_configuracion_queda_en_app_state_settings(monkeypatch, import_app_main):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("APP_NAME", "Nombre-de-prueba")
    monkeypatch.setenv("SECRET_KEY", "clave-ficticia-T06")

    settings = import_app_main().app.state.settings

    assert settings.app_env.value == "test"
    assert settings.app_name == "Nombre-de-prueba"
    assert settings.secret_key == "clave-ficticia-T06"


def test_configuracion_invalida_impide_crear_la_aplicacion(monkeypatch, import_app_main):
    from app.config import ConfigurationError

    monkeypatch.setenv("APP_ENV", "production")

    with pytest.raises(ConfigurationError):
        import_app_main()

    import sys

    assert "app.main" not in sys.modules
