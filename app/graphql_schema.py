"""GraphQL schema (Strawberry) exposed at /graphql.

Read-only queries over the same SQLite database the REST API uses, so testers
can practise contract/data testing across both protocols. The database session
is injected via the GraphQL context (`get_context`), which means it honours the
same dependency override the REST API uses under test.

Browse the schema interactively via GraphiQL at /graphql.
"""

from __future__ import annotations

import strawberry
from fastapi import Depends
from sqlalchemy.orm import Session
from strawberry.types import Info

from . import models
from .data import PLANS
from .database import get_db


async def get_context(db: Session = Depends(get_db)) -> dict:
    """Provide the request-scoped DB session to resolvers."""
    return {"db": db}


def _db(info: Info) -> Session:
    return info.context["db"]


@strawberry.type
class Plan:
    id: str
    name: str
    amount: int
    currency: str


@strawberry.type
class Payment:
    id: str
    user_id: str
    plan_id: str
    status: str
    reason: str | None
    amount: int
    currency: str


@strawberry.type
class Subscription:
    id: str
    user_id: str
    plan_id: str
    plan_name: str
    amount: int
    currency: str
    status: str


@strawberry.type
class Query:
    @strawberry.field
    def plans(self) -> list[Plan]:
        return [Plan(**p) for p in PLANS.values()]

    @strawberry.field
    def plan(self, id: str) -> Plan | None:
        p = PLANS.get(id)
        return Plan(**p) if p else None

    @strawberry.field
    def payments(self, info: Info, limit: int = 20, offset: int = 0) -> list[Payment]:
        rows = (
            _db(info)
            .query(models.Payment)
            .order_by(models.Payment.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [
            Payment(
                id=r.id,
                user_id=r.user_id,
                plan_id=r.plan_id,
                status=r.status,
                reason=r.reason,
                amount=r.amount,
                currency=r.currency,
            )
            for r in rows
        ]

    @strawberry.field
    def subscriptions(
        self, info: Info, user_id: str | None = None
    ) -> list[Subscription]:
        query = _db(info).query(models.Subscription)
        if user_id is not None:
            query = query.filter_by(user_id=user_id)
        rows = query.order_by(models.Subscription.created_at.desc()).all()
        return [
            Subscription(
                id=r.id,
                user_id=r.user_id,
                plan_id=r.plan_id,
                plan_name=r.plan_name,
                amount=r.amount,
                currency=r.currency,
                status=r.status,
            )
            for r in rows
        ]


schema = strawberry.Schema(query=Query)
