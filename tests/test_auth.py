from tests.conftest import VALID_USER, login_token, register


def test_login_success(client):
    register(client)
    resp = client.post(
        "/auth/login",
        json={"email": VALID_USER["email"], "password": VALID_USER["password"]},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"].startswith("tkn_")


def test_user_not_found(client):
    resp = client.post(
        "/auth/login", json={"email": "nobody@test.com", "password": "password123"}
    )
    assert resp.status_code == 404


def test_invalid_password(client):
    register(client)
    resp = client.post(
        "/auth/login", json={"email": VALID_USER["email"], "password": "wrongpass1"}
    )
    assert resp.status_code == 401


def test_account_locks_after_repeated_failures(client):
    register(client)
    for _ in range(3):
        client.post(
            "/auth/login",
            json={"email": VALID_USER["email"], "password": "wrongpass1"},
        )
    # Even the correct password now returns 423 Locked.
    resp = client.post(
        "/auth/login",
        json={"email": VALID_USER["email"], "password": VALID_USER["password"]},
    )
    assert resp.status_code == 423


def test_token_grants_access_to_protected_route(client):
    register(client)
    token = login_token(client)
    resp = client.get("/profile", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200


def test_protected_route_requires_token(client):
    assert client.get("/profile").status_code == 401  # missing credentials
    bad = client.get("/profile", headers={"Authorization": "Bearer nope"})
    assert bad.status_code == 401
