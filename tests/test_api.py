import sys
from pathlib import Path

import pytest

# a pasta se chama "fastapi", então entra no path só depois do pacote real ser importado
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "fastapi"))

from main import app  # noqa: E402
from rate_limit import limiter  # noqa: E402

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_rate_limit():
    limiter.reset()


def login(username, password):
    r = client.post("/auth/token", data={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_acesso_sem_token():
    assert client.get("/predictions").status_code == 401
    assert client.get("/predictions/1").status_code == 401
    assert client.post("/predict", json={"text": "meu pedido atrasou"}).status_code == 401


def test_recurso_de_outro_usuario():
    admin = login("admin", "AdminInfnet2026!")
    fernanda = login("fernanda", "Fernanda2026!")

    # cada um vê o que é seu
    minhas = client.get("/predictions", headers=fernanda).json()
    assert minhas and all(p["owner_id"] == minhas[0]["owner_id"] for p in minhas)

    # a predição 1 é do admin: o admin acessa, a fernanda não
    assert client.get("/predictions/1", headers=admin).status_code == 200
    r = client.get("/predictions/1", headers=fernanda)
    assert r.status_code == 404
    assert "I cannot connect" not in r.text


def test_campo_extra_no_body():
    admin = login("admin", "AdminInfnet2026!")
    r = client.post("/predict", headers=admin, json={"text": "refund please", "owner_id": 2})
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "extra_forbidden"


def test_rate_limit_no_login():
    codigos = [
        client.post("/auth/token", data={"username": "admin", "password": "errada"}).status_code
        for _ in range(11)
    ]
    assert codigos[:10] == [401] * 10
    assert codigos[10] == 429


def test_headers_de_seguranca():
    h = client.get("/health").headers
    assert "max-age" in h["strict-transport-security"]
    assert h["x-frame-options"] == "DENY"
    assert h["x-content-type-options"] == "nosniff"
    assert "default-src" in h["content-security-policy"]


def test_cors_so_para_origem_permitida():
    ok = client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert ok.headers["access-control-allow-origin"] == "http://localhost:3000"
    ruim = client.get("/health", headers={"Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in ruim.headers
