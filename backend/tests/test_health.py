from fastapi.testclient import TestClient

from main import app


def test_public_health_without_account_or_database(monkeypatch):
    monkeypatch.delenv("MIGRATION_DATABASE_URL", raising=False)
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
