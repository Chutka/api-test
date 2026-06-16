def test_list_plans(client):
    resp = client.get("/plans")
    assert resp.status_code == 200
    plans = resp.json()
    assert len(plans) == 3
    assert {p["id"] for p in plans} == {"plan1", "plan2", "plan3"}


def test_get_plan(client):
    resp = client.get("/plans/plan2")
    assert resp.status_code == 200
    assert resp.json() == {
        "id": "plan2",
        "name": "plan2",
        "amount": 50,
        "currency": "USD",
    }


def test_get_unknown_plan_404(client):
    assert client.get("/plans/nope").status_code == 404
