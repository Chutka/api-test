from tests.conftest import VALID_CARD


def test_tokenize_success(client):
    resp = client.post("/payments/tokenize", json=VALID_CARD)
    assert resp.status_code == 201
    assert resp.json()["card_token"].startswith("tok_")


def test_card_number_and_cvv_not_returned(client):
    body = client.post("/payments/tokenize", json=VALID_CARD).json()
    assert "card_number" not in body
    assert "cvv" not in body


def test_invalid_luhn(client):
    payload = {**VALID_CARD, "card_number": "4111111111111112"}
    assert client.post("/payments/tokenize", json=payload).status_code == 422


def test_short_card_number(client):
    payload = {**VALID_CARD, "card_number": "411111"}
    assert client.post("/payments/tokenize", json=payload).status_code == 422


def test_bad_cvv(client):
    payload = {**VALID_CARD, "cvv": "1"}
    assert client.post("/payments/tokenize", json=payload).status_code == 422


def test_expired_card(client):
    payload = {**VALID_CARD, "expiry_year": "2000"}
    assert client.post("/payments/tokenize", json=payload).status_code == 422


def test_invalid_cardholder_name(client):
    payload = {**VALID_CARD, "cardholder_name": "John123"}
    assert client.post("/payments/tokenize", json=payload).status_code == 422


def test_bad_month(client):
    payload = {**VALID_CARD, "expiry_month": "13"}
    assert client.post("/payments/tokenize", json=payload).status_code == 422
