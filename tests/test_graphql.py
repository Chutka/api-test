from tests.conftest import auth_header, login_token, register, tokenize


def test_graphql_plans(client):
    resp = client.post("/graphql", json={"query": "{ plans { id amount currency } }"})
    assert resp.status_code == 200
    plans = resp.json()["data"]["plans"]
    assert len(plans) == 3


def test_graphql_payments_after_charge(client):
    user = register(client)
    bearer = login_token(client)
    token = tokenize(client)
    client.post(
        "/subscriptions",
        json={"plan_id": "plan1", "card_token": token},
        headers=auth_header(bearer),
    )
    resp = client.post(
        "/graphql",
        json={"query": "{ payments { status amount } subscriptions { planName } }"},
    )
    data = resp.json()["data"]
    assert data["payments"][0]["status"] == "SETTLED"
    assert data["subscriptions"][0]["planName"] == "plan1"
