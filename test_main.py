import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import httpx
import pytest
from fastapi.testclient import TestClient
from openai import APIError, RateLimitError

import hola
import main


def _fake_completion(payload: dict):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload, ensure_ascii=False)))]
    )


@pytest.fixture(autouse=True)
def limpiar_estado():
    main.cache_recetas.clear()
    main.historial_ips.clear()
    yield
    main.cache_recetas.clear()
    main.historial_ips.clear()


def test_hola_sumar():
    client = TestClient(hola.app)
    r = client.get("/sumar", params={"a": 12.5, "b": 7.5})
    assert r.status_code == 200
    assert r.json() == {"resultado": 20.0}


def test_estado_salud_y_cabeceras():
    client = TestClient(main.app)
    r = client.get("/")
    assert r.status_code == 200
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "DENY"
    data = r.json()
    assert data["estado"] == "ok"
    assert "proveedor" in data
    assert "modelo" in data


def test_generar_recetas_y_cache(monkeypatch):
    payload = {
        "recetas": [
            {
                "receta_nombre": "Flan de vainilla sin gluten",
                "tiempo_minutos": 35,
                "dificultad": "fácil",
                "ingredientes": ["4 huevos", "500 ml leche", "100 g azúcar"],
                "pasos": ["Batir los huevos con el azúcar.", "Añadir la leche y hornear al baño María."],
            }
        ]
    }
    mock_create = MagicMock(return_value=_fake_completion(payload))
    monkeypatch.setattr(main.client.chat.completions, "create", mock_create)

    client = TestClient(main.app)
    r1 = client.get("/recetas/generar", params={"tipo": "postres", "cantidad": 1, "sin": "gluten"})
    assert r1.status_code == 200
    assert r1.headers["X-Cache"] == "MISS"
    assert r1.json()[0]["dificultad"] == "fácil"
    assert r1.json()[0]["tiempo_minutos"] == 35
    assert mock_create.call_count == 1

    r2 = client.get("/recetas/generar", params={"tipo": "postres", "cantidad": 1, "sin": "gluten"})
    assert r2.status_code == 200
    assert r2.headers["X-Cache"] == "HIT"
    assert mock_create.call_count == 1


def test_validacion_parametros_y_caracteres():
    client = TestClient(main.app)
    assert client.get("/recetas/generar").status_code == 422
    assert client.get("/recetas/generar", params={"tipo": "a"}).status_code == 422
    assert client.get("/recetas/generar", params={"tipo": "postres", "cantidad": 99}).status_code == 422
    assert client.get("/recetas/generar", params={"tipo": "<script>alert(1)</script>"}).status_code == 422


def test_rate_limit_por_ip(monkeypatch):
    payload = {
        "recetas": [
            {
                "receta_nombre": "Tostada con tomate",
                "tiempo_minutos": 5,
                "dificultad": "fácil",
                "ingredientes": ["Pan", "Tomate", "Aceite"],
                "pasos": ["Tostar el pan.", "Añadir tomate rallado y aceite."],
            }
        ]
    }
    monkeypatch.setattr(main.client.chat.completions, "create", MagicMock(return_value=_fake_completion(payload)))
    client = TestClient(main.app)

    for _ in range(main.RATE_LIMIT_MAX):
        r = client.get("/recetas/generar", params={"tipo": "desayunos", "cantidad": 1})
        assert r.status_code == 200

    r_extra = client.get("/recetas/generar", params={"tipo": "desayunos", "cantidad": 1})
    assert r_extra.status_code == 429


def test_error_rate_limit_devuelve_429(monkeypatch):
    req = httpx.Request("POST", "https://example.com")
    resp = httpx.Response(429, request=req)
    monkeypatch.setattr(
        main.client.chat.completions,
        "create",
        MagicMock(side_effect=RateLimitError("cuota agotada", response=resp, body=None)),
    )

    client = TestClient(main.app)
    r = client.get("/recetas/generar", params={"tipo": "postres"})
    assert r.status_code == 429


def test_error_proveedor_devuelve_502(monkeypatch):
    req = httpx.Request("POST", "https://example.com")
    monkeypatch.setattr(
        main.client.chat.completions,
        "create",
        MagicMock(side_effect=APIError("fallo proveedor", request=req, body=None)),
    )

    client = TestClient(main.app)
    r = client.get("/recetas/generar", params={"tipo": "postres"})
    assert r.status_code == 502


def test_esquema_invalido_devuelve_502(monkeypatch):
    monkeypatch.setattr(
        main.client.chat.completions,
        "create",
        MagicMock(return_value=_fake_completion({"mal": "formato"})),
    )

    client = TestClient(main.app)
    r = client.get("/recetas/generar", params={"tipo": "postres"})
    assert r.status_code == 502
