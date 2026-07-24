"""
Tests for registration, login, validation, and JWT protection.
"""


def test_register_success(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Alice Example",
            "email": "alice@example.com",
            "password": "Passw0rd1",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "alice@example.com"
    assert "hashed_password" not in body


def test_register_duplicate_email_fails(client):
    payload = {
        "full_name": "Bob Example",
        "email": "bob@example.com",
        "password": "Passw0rd1",
    }
    first = client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post("/api/v1/auth/register", json=payload)
    assert second.status_code == 409
    assert second.json()["success"] is False


def test_register_weak_password_fails_validation(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Carol Example",
            "email": "carol@example.com",
            "password": "weak",
        },
    )
    assert response.status_code == 422


def test_login_success_returns_token(client):
    payload = {
        "full_name": "Dave Example",
        "email": "dave@example.com",
        "password": "Passw0rd1",
    }
    client.post("/api/v1/auth/register", json=payload)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and len(body["access_token"]) > 10


def test_login_wrong_password_fails(client):
    payload = {
        "full_name": "Eve Example",
        "email": "eve@example.com",
        "password": "Passw0rd1",
    }
    client.post("/api/v1/auth/register", json=payload)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": payload["email"], "password": "WrongPassword1"},
    )
    assert response.status_code == 401


def test_protected_endpoint_requires_token(client):
    response = client.get("/api/v1/tasks/dashboard")
    assert response.status_code in (401, 403)
