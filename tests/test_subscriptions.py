import pytest

from tests.conftest import auth_header, login_token, register, tokenize


def _setup(client):
    register(client)
    return login_token(client)


def test_subscription_success(client):
    bearer = _setup(client)
    token = tokenize(client, card_number="4111111111111111")  # SETTLED
    resp = client.post(
        "/subscriptions",
        json={"plan_id": "plan2", "card_token": token},
        headers=auth_header(bearer),
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["subscription_id"].startswith("sub_")
    assert body["payment_status"] == "SETTLED"
    assert body["plan_name"] == "plan2"
    assert body["amount"] == 50
    assert body["currency"] == "USD"


def test_subscription_requires_auth(client):
    register(client)
    token = tokenize(client)
    resp = client.post(
        "/subscriptions", json={"plan_id": "plan1", "card_token": token}
    )
    assert resp.status_code == 401


@pytest.mark.parametrize(
    "card_number,http_status",
    [
        ("4000000000000002", 402),  # DECLINED
        ("4000000000003220", 402),  # 3DS_REQUIRED
        ("4000000000009995", 409),  # DUPLICATE_TRANSACTION
        ("4000000000000259", 504),  # TIMEOUT
        ("4000000000000119", 502),  # PROVIDER_ERROR
    ],
)
def test_subscription_failure_codes(client, card_number, http_status):
    bearer = _setup(client)
    token = tokenize(client, card_number=card_number)
    resp = client.post(
        "/subscriptions",
        json={"plan_id": "plan1", "card_token": token},
        headers=auth_header(bearer),
    )
    assert resp.status_code == http_status


def test_failed_payment_is_recorded_but_no_subscription(client):
    bearer = _setup(client)
    token = tokenize(client, card_number="4000000000000002")  # DECLINED
    client.post(
        "/subscriptions",
        json={"plan_id": "plan1", "card_token": token},
        headers=auth_header(bearer),
    )
    profile = client.get("/profile", headers=auth_header(bearer)).json()
    assert profile["subscription"] is None
    assert len(profile["payments"]) == 1
    assert profile["payments"][0]["status"] == "DECLINED"


def test_profile_reflects_subscription(client):
    bearer = _setup(client)
    token = tokenize(client)
    client.post(
        "/subscriptions",
        json={"plan_id": "plan3", "card_token": token},
        headers=auth_header(bearer),
    )
    profile = client.get("/profile", headers=auth_header(bearer)).json()
    assert profile["subscription"]["plan_name"] == "plan3"
    assert profile["user"]["email"] == "john.smith@test.com"
