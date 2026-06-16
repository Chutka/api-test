# SaaS Subscription Platform — API Testing Playground

A local training backend that simulates a **SaaS subscription purchase** with a
**mock Worldpay payment gateway**. Built for QA engineers to practise API,
integration, contract, payment-flow, authentication, validation and
error-handling testing.

> ⚠️ This is a deliberately insecure training app. Passwords are stored in plain
> text on purpose, and auth is a toy bearer-token scheme. Never use any of this
> in production.

## Tech stack

- Python 3.13+
- FastAPI + Uvicorn
- Pydantic (request validation)
- SQLAlchemy 2.0 + SQLite
- Strawberry GraphQL
- Swagger/OpenAPI + ReDoc docs
- pytest (integration tests)
- Docker support

## Quick start

### Local (uv)

```bash
uv sync                                   # create venv + install deps
uv run uvicorn app.main:app --reload      # serve at http://127.0.0.1:8000
```

### Local (pip)

```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload
```

### Docker

```bash
docker compose up --build                 # serves at http://127.0.0.1:8000
```

### Interactive docs

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- GraphiQL: http://127.0.0.1:8000/graphql

## Business flow

```
register → login → tokenize card → create subscription
                                        │
                                        ▼
                              mock Worldpay gateway
                                        │
                            store payment result + create
                            subscription if payment succeeds
```

## Endpoints

| Method | Path                  | Auth   | Description |
|--------|-----------------------|--------|-------------|
| GET    | `/health`             | –      | Health check |
| GET    | `/plans`              | –      | List subscription plans |
| GET    | `/plans/{id}`         | –      | Get one plan |
| POST   | `/users/register`     | –      | Register a user (validated) |
| POST   | `/auth/login`         | –      | Log in, returns bearer token |
| POST   | `/payments/tokenize`  | –      | Exchange card data for a token |
| POST   | `/payments/charge`    | –      | Charge a token via the mock gateway |
| GET    | `/payments`           | Bearer | Paginated payment history |
| POST   | `/subscriptions`      | Bearer | Full purchase flow |
| GET    | `/profile`            | Bearer | User + subscription + payments |
| POST   | `/graphql`            | –      | Read-only GraphQL queries |

## Subscription plans

| Plan  | Amount | Currency |
|-------|--------|----------|
| plan1 | 10     | USD      |
| plan2 | 50     | USD      |
| plan3 | 100    | USD      |

## Authentication scenarios

- **User not found** → `404`
- **Invalid password** → `401`
- **Account locked** → `423` (locks after 3 consecutive failed logins)

## Validation scenarios (registration)

`first_name`/`last_name`: required, 2–50 chars, letters only.
`address`: required, 5–200 chars. `email`: valid format + unique (`409` on
duplicate). `password`: 8–64 chars. Field errors return `422`.

## Card tokenization

`POST /payments/tokenize` validates **card length**, the **Luhn checksum**,
**CVV length**, **expiry** (rejects expired cards) and **cardholder name**.
The card number and CVV are **never stored** — only a token, the last four
digits, the brand and the gateway scenario.

## Payment gateway scenarios & test cards

The mock gateway returns a deterministic outcome based on the card you tokenize.
All numbers are Luhn-valid.

| Test card            | Gateway status          | Reason               |
|----------------------|-------------------------|----------------------|
| 4111111111111111     | `SETTLED`               | –                    |
| 5555555555554444     | `SETTLED`               | –                    |
| 378282246310005      | `SETTLED`               | –                    |
| 4242424242424242     | `AUTHORIZED`            | –                    |
| 5105105105105100     | `AUTHORIZED`            | –                    |
| 4000000000000002     | `DECLINED`              | `INSUFFICIENT_FUNDS` |
| 4000000000000127     | `DECLINED`              | `INVALID_CARD`       |
| 4000000000000069     | `DECLINED`              | `FRAUD_SUSPECTED`    |
| 4000000000003220     | `3DS_REQUIRED`          | –                    |
| 4000000000000259     | `TIMEOUT`               | –                    |
| 4000000000000119     | `PROVIDER_ERROR`        | –                    |
| 4000000000009995     | `DUPLICATE_TRANSACTION` | –                    |

`POST /payments/charge` always returns `200` with the raw gateway
status/reason. `POST /subscriptions` maps non-success outcomes to HTTP codes:
`402` declined/3DS, `409` duplicate, `502` provider error, `504` timeout. The
payment is recorded either way; the subscription is created only on
`AUTHORIZED`/`SETTLED`.

## Running the tests

### pytest (integration)

```bash
uv run pytest
```

Tests run against an isolated in-memory SQLite database — no server needed.

### Postman

Import `postman/SaaS-Subscription-Platform.postman_collection.json`. The
requests are ordered for a full run and capture `token`/`user_id`/`card_token`
automatically. Or run headless with Newman:

```bash
newman run postman/SaaS-Subscription-Platform.postman_collection.json
```

### Playwright (API)

```bash
uv run uvicorn app.main:app          # terminal 1: start the server
cd playwright && npm install && npx playwright test   # terminal 2
```

## Project layout

```
app/
  main.py            FastAPI app + router/GraphQL wiring
  config.py          env-driven settings
  database.py        SQLAlchemy engine/session/Base
  models.py          ORM models (User, CardToken, Payment, Subscription)
  schemas.py         Pydantic request/response models + validators
  security.py        bearer-token auth
  gateway.py         mock Worldpay gateway (separate service module)
  services.py        shared charge logic
  data.py            plans + test-card → scenario map
  ids.py             prefixed id helpers
  graphql_schema.py  Strawberry GraphQL schema
  routers/           plans, users, auth, payments, subscriptions, profile
tests/               pytest integration tests
postman/             Postman collection
playwright/          Playwright API tests
```
