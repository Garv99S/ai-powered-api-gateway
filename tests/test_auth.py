import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.user_store import user_store


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def reset_users():

    user_store.users.clear()


def register_user(client):
    return client.post(
        "/auth/register", json={"username": "gaurav", "password": "SecurePassword123"}
    )


def test_successful_registration(client):

    response = register_user(client)

    assert response.status_code == 201

    assert response.json()["username"] == "gaurav"


def test_duplicate_registration(client):

    register_user(client)

    response = register_user(client)

    assert response.status_code == 409


def test_successful_login(client):

    register_user(client)

    response = client.post(
        "/auth/login", json={"username": "gaurav", "password": "SecurePassword123"}
    )

    assert response.status_code == 200

    assert "access_token" in response.json()

    assert response.json()["token_type"] == "bearer"


def test_incorrect_password(client):

    register_user(client)

    response = client.post(
        "/auth/login", json={"username": "gaurav", "password": "WrongPassword123"}
    )

    assert response.status_code == 401


def test_protected_endpoint_without_token(client):

    response = client.get("/gateway/test")

    assert response.status_code == 401


def test_protected_endpoint_with_valid_token(client):
    register_user(client)

    login_response = client.post(
        "/auth/login", json={"username": "gaurav", "password": "SecurePassword123"}
    )

    token = login_response.json()["access_token"]

    response = client.get("/gateway/test", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["authenticated_user"] == "gaurav"


def test_invalid_token(client):

    response = client.get(
        "/gateway/test", headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401


def test_password_is_not_stored_in_plain_text(client):

    register_user(client)

    stored_user = user_store.get_user("gaurav")

    assert stored_user["hashed_password"] != "SecurePassword123"

    assert stored_user["hashed_password"].startswith("$argon2id$")
