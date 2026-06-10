"""API Testing Playground.

A small FastAPI app for practising API testing. It offers a spread of REST
endpoints with different shapes of response (lists, single objects, created
resources, no-content deletes, errors, query/path params, headers, a slow
endpoint and a flaky one), one bearer-token protected endpoint, and a GraphQL
endpoint.

Interactive docs:
  - Swagger UI : http://127.0.0.1:8000/docs
  - ReDoc      : http://127.0.0.1:8000/redoc
  - GraphQL    : http://127.0.0.1:8000/graphql
"""

from __future__ import annotations

import asyncio
import random
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from strawberry.fastapi import GraphQLRouter

from . import data
from .graphql_schema import schema
from .models import (
    HealthResponse,
    LoginRequest,
    Message,
    Product,
    ProductCreate,
    TokenResponse,
    User,
    UserCreate,
)

app = FastAPI(
    title="API Testing Playground",
    description=(
        "A practice API with REST + GraphQL endpoints, varied responses, and a "
        "bearer-token protected route. See `/docs` for Swagger UI."
    ),
    version="1.0.0",
)

# Mount GraphQL at /graphql (GET serves the GraphiQL explorer in a browser).
app.include_router(GraphQLRouter(schema), prefix="/graphql")

bearer_scheme = HTTPBearer(auto_error=True)


def require_token(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    """Validate the bearer token; raise 401 if missing or wrong."""
    if credentials.credentials != data.VALID_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials


# --------------------------------------------------------------------------- #
# Meta
# --------------------------------------------------------------------------- #


@app.get("/", response_model=Message, tags=["meta"])
def root() -> Message:
    """Friendly landing message pointing at the docs."""
    return Message(message="API Testing Playground — see /docs for Swagger UI")


@app.get("/health", response_model=HealthResponse, tags=["meta"])
def health() -> HealthResponse:
    """Simple health check."""
    return HealthResponse(status="ok", version=app.version)


# --------------------------------------------------------------------------- #
# Users
# --------------------------------------------------------------------------- #


@app.get("/users", response_model=list[User], tags=["users"])
def list_users() -> list[dict]:
    """Return all users (a list response)."""
    return data.USERS


@app.get("/users/{user_id}", response_model=User, tags=["users"])
def get_user(user_id: int) -> dict:
    """Return one user by id (path param), or 404 if not found."""
    user = next((u for u in data.USERS if u["id"] == user_id), None)
    if user is None:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    return user


@app.post("/users", response_model=User, status_code=201, tags=["users"])
def create_user(payload: UserCreate) -> dict:
    """Create a user (201 + created resource)."""
    record = {"id": data.next_user_id(), **payload.model_dump()}
    data.USERS.append(record)
    return record


@app.delete("/users/{user_id}", status_code=204, tags=["users"])
def delete_user(user_id: int) -> Response:
    """Delete a user (204 No Content), or 404 if not found."""
    user = next((u for u in data.USERS if u["id"] == user_id), None)
    if user is None:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    data.USERS.remove(user)
    return Response(status_code=204)


# --------------------------------------------------------------------------- #
# Products
# --------------------------------------------------------------------------- #


@app.get("/products", response_model=list[Product], tags=["products"])
def list_products(
    in_stock: bool | None = Query(
        None, description="Filter by stock availability"
    ),
    max_price: float | None = Query(None, gt=0, description="Maximum price"),
) -> list[dict]:
    """Return products, optionally filtered by query params."""
    items = data.PRODUCTS
    if in_stock is not None:
        items = [p for p in items if p["in_stock"] == in_stock]
    if max_price is not None:
        items = [p for p in items if p["price"] <= max_price]
    return items


@app.post("/products", response_model=Product, status_code=201, tags=["products"])
def create_product(payload: ProductCreate) -> dict:
    """Create a product (201 + created resource)."""
    record = {"id": data.next_product_id(), **payload.model_dump()}
    data.PRODUCTS.append(record)
    return record


# --------------------------------------------------------------------------- #
# Auth
# --------------------------------------------------------------------------- #


@app.post("/auth/login", response_model=TokenResponse, tags=["auth"])
def login(payload: LoginRequest) -> TokenResponse:
    """Exchange any non-empty username/password for the demo bearer token.

    This is intentionally fake — it always returns the same token so you have
    something to put in the `Authorization: Bearer <token>` header.
    """
    if not payload.username or not payload.password:
        raise HTTPException(status_code=400, detail="username and password required")
    return TokenResponse(access_token=data.VALID_TOKEN)


@app.get("/auth/me", response_model=User, tags=["auth"])
def me(_: str = Depends(require_token)) -> dict:
    """Protected endpoint: returns the current user. Requires a bearer token."""
    return data.USERS[0]


# --------------------------------------------------------------------------- #
# Behaviour demos (headers, slow, flaky, echo)
# --------------------------------------------------------------------------- #


@app.get("/headers", response_model=dict, tags=["demo"])
def show_headers(user_agent: str | None = Header(None)) -> dict:
    """Echo back a request header (the User-Agent) plus a server timestamp."""
    return {
        "user_agent": user_agent,
        "server_time": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/slow", response_model=Message, tags=["demo"])
async def slow(seconds: float = Query(1.0, ge=0, le=10)) -> Message:
    """Sleep for `seconds` then respond — handy for timeout testing."""
    await asyncio.sleep(seconds)
    return Message(message=f"Waited {seconds} seconds")


@app.get("/flaky", response_model=Message, tags=["demo"])
def flaky() -> Message:
    """Fail (~50% of the time) with a 503 — handy for retry testing."""
    if random.random() < 0.5:
        raise HTTPException(status_code=503, detail="Service temporarily unavailable")
    return Message(message="Lucky! The request succeeded.")


@app.post("/echo", response_model=dict, tags=["demo"])
def echo(payload: dict) -> dict:
    """Return whatever JSON object you send, wrapped with an echo marker."""
    return {"echoed": payload}
