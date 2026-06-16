import pytest

from tests.conftest import (
    VALID_CARD,
    auth_header,
    login_token,
    register,
    tokenize,
)

# card_number -> (gateway status, reason)
CARD_SCENARIOS = {
    "4111111111111111": ("SETTLED", None),
    "4242424242424242": ("AUTHORIZED", None),
    "4000000000000002": ("DECLINED", "INSUFFICIENT_FUNDS"),
    "4000000000000127": ("DECLINED", "INVALID_CARD"),
    "4000000000000069": ("DECLINED", "FRAUD_SUSPECTED"),
    "4000000000003220": ("3DS_REQUIRED", None),
    "4000000000000259": ("TIMEOUT", None),
    "4000000000000119": ("PROVIDER_ERROR", None),
    "4000000000009995": ("DUPLICATE_TRANSACTION", None),
}


@pytest.mark.parametrize("card_number,expected", CARD_SCENARIOS.items())
def test_charge_scenarios(client, card_number, expected):
    user = register(client)
    token = tokenize(client, card_number=card_number)
    resp = client.post(
        "/payments/charge",
        json={"user_id": user["user_id"], "plan_id": "plan1", "card_token": token},
    )
    assert resp.status_code == 200
    status, reason = expected
    assert resp.json()["status"] == status
    assert resp.json()["reason"] == reason


def test_charge_unknown_user(client):
    token = tokenize(client)
    resp = client.post(
        "/payments/charge",
        json={"user_id": "usr_missing", "plan_id": "plan1", "card_token": token},
    )
    assert resp.status_code == 404


def test_charge_unknown_token(client):
    user = register(client)
    resp = client.post(
        "/payments/charge",
        json={"user_id": user["user_id"], "plan_id": "plan1", "card_token": "tok_x"},
    )
    assert resp.status_code == 404


def test_payments_list_requires_auth(client):
    assert client.get("/payments").status_code == 401


def test_payments_pagination(client):
    user = register(client)
    token = tokenize(client)
    for _ in range(3):
        client.post(
            "/payments/charge",
            json={
                "user_id": user["user_id"],
                "plan_id": "plan1",
                "card_token": token,
            },
        )
    bearer = login_token(client)
    resp = client.get("/payments?limit=2&offset=0", headers=auth_header(bearer))
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 3
    assert body["limit"] == 2
    assert len(body["items"]) == 2
