# API Testing Playground

A small **FastAPI** app for practising API testing skills. It exposes a spread
of REST endpoints with different response shapes, one **bearer-token protected**
endpoint, auto-generated **Swagger** docs, and a **GraphQL** endpoint.

The data lives in memory and is shared between REST and GraphQL, so you can
mutate via one and read via the other. Restarting the server resets everything.

## Tech stack

- [FastAPI](https://fastapi.tiangolo.com/) — REST + automatic OpenAPI/Swagger
- [Strawberry](https://strawberry.rocks/) — GraphQL
- [Uvicorn](https://www.uvicorn.org/) — ASGI server
- [uv](https://docs.astral.sh/uv/) — package manager

## Setup & run

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) installed.

```bash
# Install dependencies (creates a .venv automatically)
uv sync

# Run the server with auto-reload
uv run uvicorn app.main:app --reload
```

The API is then available at <http://127.0.0.1:8000>.

| What            | URL                                      |
| --------------- | ---------------------------------------- |
| Swagger UI      | <http://127.0.0.1:8000/docs>             |
| ReDoc           | <http://127.0.0.1:8000/redoc>            |
| OpenAPI schema  | <http://127.0.0.1:8000/openapi.json>     |
| GraphiQL (GQL)  | <http://127.0.0.1:8000/graphql>          |

## REST endpoints

| Method   | Path               | Auth   | What it shows                                   |
| -------- | ------------------ | ------ | ----------------------------------------------- |
| `GET`    | `/`                | —      | Landing message                                 |
| `GET`    | `/health`          | —      | Health check object                             |
| `GET`    | `/users`           | —      | List response                                   |
| `GET`    | `/users/{id}`      | —      | Single object by **path param** (404 if absent) |
| `POST`   | `/users`           | —      | Create resource → **201**                       |
| `DELETE` | `/users/{id}`      | —      | **204 No Content** (404 if absent)              |
| `GET`    | `/products`        | —      | List with **query-param** filters               |
| `POST`   | `/products`        | —      | Create resource → **201**                       |
| `POST`   | `/auth/login`      | —      | Returns a bearer token                          |
| `GET`    | `/auth/me`         | **✓**  | **Protected** — requires bearer token           |
| `GET`    | `/headers`         | —      | Echoes a request **header**                     |
| `GET`    | `/slow`            | —      | **Delayed** response (timeout testing)          |
| `GET`    | `/flaky`           | —      | Fails ~50% with **503** (retry testing)         |
| `POST`   | `/echo`            | —      | Echoes back the JSON you send                   |

### Examples

```bash
# List users
curl http://127.0.0.1:8000/users

# Get one user (or a 404)
curl http://127.0.0.1:8000/users/1
curl -i http://127.0.0.1:8000/users/999

# Create a user (201)
curl -X POST http://127.0.0.1:8000/users \
  -H 'Content-Type: application/json' \
  -d '{"name":"Katherine Johnson","email":"katherine@example.com","role":"user"}'

# Delete a user (204)
curl -i -X DELETE http://127.0.0.1:8000/users/2

# Filter products with query params
curl "http://127.0.0.1:8000/products?in_stock=true&max_price=50"

# Slow + flaky endpoints
curl "http://127.0.0.1:8000/slow?seconds=2"
curl -i http://127.0.0.1:8000/flaky
```

## Authentication (bearer token)

The protected endpoint is `GET /auth/me`. Get a token from `/auth/login`
(any non-empty username/password works — it always returns the same demo
token, `secret-token-123`), then send it in the `Authorization` header.

```bash
# 1. Log in to get a token
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"demo","password":"password"}' | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# 2. Call the protected endpoint with the token
curl http://127.0.0.1:8000/auth/me -H "Authorization: Bearer $TOKEN"

# Without a token you get 401:
curl -i http://127.0.0.1:8000/auth/me
```

In Swagger UI, click **Authorize** (top right) and paste the token.

## GraphQL

The GraphQL endpoint is at `/graphql`. Open it in a browser for the interactive
**GraphiQL** explorer, or POST queries directly.

### Schema

- **Queries**
  - `users` → list of users
  - `user(id: Int!)` → single user or null
  - `products(inStock: Boolean)` → list of products, optionally filtered
- **Mutations**
  - `addUser(name: String!, email: String!, role: String = "user")` → created user

### Examples

```bash
# Query in-stock products
curl -X POST http://127.0.0.1:8000/graphql \
  -H 'Content-Type: application/json' \
  -d '{"query":"{ products(inStock: true) { id name price } }"}'

# Query a single user
curl -X POST http://127.0.0.1:8000/graphql \
  -H 'Content-Type: application/json' \
  -d '{"query":"{ user(id: 1) { name email role } }"}'

# Mutation: add a user
curl -X POST http://127.0.0.1:8000/graphql \
  -H 'Content-Type: application/json' \
  -d '{"query":"mutation { addUser(name: \"Mary Jackson\", email: \"mary@example.com\") { id name } }"}'
```

## Project layout

```
app/
├── __init__.py
├── main.py            # FastAPI app + all REST endpoints + GraphQL mount
├── models.py          # Pydantic request/response models (drive Swagger schema)
├── graphql_schema.py  # Strawberry GraphQL schema
└── data.py            # Shared in-memory sample data
pyproject.toml         # Dependencies (managed by uv)
README.md
```

## Ideas for practice

- Assert status codes: 200, 201, 204, 400, 401, 404, 503.
- Validate response bodies against the OpenAPI schema (`/openapi.json`).
- Test the auth flow: missing token, wrong token, valid token.
- Add retries around `/flaky` and timeouts around `/slow`.
- Round-trip data: create via REST, read via GraphQL.
