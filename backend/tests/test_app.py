"""Smoke test: app boots and health endpoint responds."""
from app.main import app
from fastapi.testclient import TestClient


def test_root_and_health():
    # TestClient triggers the lifespan (init_db + sanctions.refresh).
    # sanctions.refresh may fail offline but the app must still boot.
    with TestClient(app) as client:
        r = client.get("/")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

        r = client.get("/health")
        assert r.status_code == 200
        assert "sanctions_loaded" in r.json()
