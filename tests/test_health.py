import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_root_endpoint(client):

    response = client.get("/")

    assert response.status_code == 200

    assert response.json()["version"] == "0.2.0"


def test_liveness_endpoint(client):

    response = client.get("/health/live")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "alive"
    assert data["service"] == "ai-api-gateway"
