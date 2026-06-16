"""Pytest fixtures: a fresh in-memory database and TestClient per test."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import security
from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client() -> TestClient:
    """A TestClient backed by a clean, isolated in-memory SQLite database."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    security._TOKENS.clear()

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

VALID_USER = {
    "first_name": "John",
    "last_name": "Smith",
    "address": "221B Baker Street, London",
    "email": "john.smith@test.com",
    "password": "password123",
}

VALID_CARD = {
    "card_number": "4111111111111111",  # -> SETTLED
    "cvv": "123",
    "expiry_month": "12",
    "expiry_year": "2030",
    "cardholder_name": "John Smith",
}


def register(client, **overrides) -> dict:
    payload = {**VALID_USER, **overrides}
    return client.post("/users/register", json=payload).json()


def login_token(client, email=VALID_USER["email"], password=VALID_USER["password"]) -> str:
    resp = client.post("/auth/login", json={"email": email, "password": password})
    return resp.json()["access_token"]


def tokenize(client, **overrides) -> str:
    payload = {**VALID_CARD, **overrides}
    return client.post("/payments/tokenize", json=payload).json()["card_token"]


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}
