"""
Shared pytest fixtures.

Each test run gets its own throwaway SQLite database (file-based, but
unique per test session and deleted afterwards) so tests never touch
the real app.db used for local development.
"""
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.database import Base, get_db
from app.main import app

TEST_DB_PATH = "./test.db"
TEST_DATABASE_URL = f"sqlite:///{TEST_DB_PATH}"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Create all tables before the test session and drop the file after."""
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def registered_user_token(client):
    """Register a fresh user and return a valid bearer token for them."""
    payload = {
        "full_name": "Pytest User",
        "email": "pytest.user@example.com",
        "password": "Passw0rd1",
    }
    # Ignore "already exists" if tests run more than once against the same DB.
    client.post("/api/v1/auth/register", json=payload)

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    token = login_resp.json()["access_token"]
    return token


@pytest.fixture
def auth_headers(registered_user_token):
    return {"Authorization": f"Bearer {registered_user_token}"}
