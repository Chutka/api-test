"""SaaS subscription platform — application entry point.

A training backend that simulates subscribing to a SaaS plan, including a mock
Worldpay payment gateway. Built for QA engineers to practise API, integration,
contract, payment-flow, auth, validation and error-handling testing.

Interactive docs:
  * Swagger UI : http://127.0.0.1:8000/docs
  * ReDoc      : http://127.0.0.1:8000/redoc
  * GraphQL    : http://127.0.0.1:8000/graphql
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

from .database import init_db
from .graphql_schema import get_context, schema
from .routers import auth, payments, plans, profile, subscriptions, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="SaaS Subscription Platform (Test Playground)",
    description=(
        "A training API that simulates a SaaS subscription purchase with a mock "
        "payment gateway. See `/docs` for Swagger UI and `/graphql` for GraphiQL."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# REST routers
app.include_router(plans.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(payments.router)
app.include_router(subscriptions.router)
app.include_router(profile.router)

# GraphQL (GET serves the GraphiQL explorer in a browser).
app.include_router(
    GraphQLRouter(schema, context_getter=get_context), prefix="/graphql"
)


@app.get("/health", tags=["meta"])
def health() -> dict:
    """Simple health check."""
    return {"status": "ok", "version": app.version}
