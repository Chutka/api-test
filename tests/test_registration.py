import pytest

from tests.conftest import VALID_USER, register


def test_register_success(client):
    resp = client.post("/users/register", json=VALID_USER)
    assert resp.status_code == 201
    body = resp.json()
    assert body["user_id"].startswith("usr_")
    assert "created_at" in body


def test_duplicate_email(client):
    register(client)
    resp = client.post("/users/register", json=VALID_USER)
    assert resp.status_code == 409


@pytest.mark.parametrize("field", ["first_name", "last_name", "address", "email", "password"])
def test_missing_field(client, field):
    payload = {k: v for k, v in VALID_USER.items() if k != field}
    assert client.post("/users/register", json=payload).status_code == 422


@pytest.mark.parametrize(
    "overrides",
    [
        {"email": "not-an-email"},
        {"password": "short"},                       # < 8 chars
        {"password": "x" * 65},                       # > 64 chars
        {"first_name": "J"},                          # < 2 chars
        {"first_name": "x" * 51},                     # > 50 chars
        {"first_name": "John3"},                      # not letters only
        {"last_name": "Smith!"},                      # not letters only
        {"address": "abc"},                           # < 5 chars
        {"address": "x" * 201},                       # > 200 chars
    ],
)
def test_validation_scenarios(client, overrides):
    payload = {**VALID_USER, **overrides}
    assert client.post("/users/register", json=payload).status_code == 422
