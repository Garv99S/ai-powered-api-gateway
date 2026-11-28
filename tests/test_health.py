from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():

    response = client.get("/")

    assert response.status_code == 200

    assert response.json()["version"] == "0.1.0"


def test_liveness_endpoint():

    response = client.get("/health/live")   

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "alive"
    assert data["service"] == "ai-api-gateway"
