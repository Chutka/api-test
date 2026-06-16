"""Shared business logic used by both the charge and subscription flows."""

from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from . import gateway, ids, models
from .data import PLANS


def process_charge(
    db: Session, user_id: str, plan_id: str, card_token: str
) -> tuple[models.Payment, gateway.GatewayResponse]:
    """Run a card token through the mock gateway and persist the result.

    Validates the user, plan and card token (404 on any miss), calls the
    gateway, stores a Payment row regardless of outcome, and returns both the
    stored payment and the raw gateway response.
    """
    user = db.get(models.User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail=f"User '{user_id}' not found")

    plan = PLANS.get(plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail=f"Plan '{plan_id}' not found")

    token = db.get(models.CardToken, card_token)
    if token is None:
        raise HTTPException(
            status_code=404, detail=f"Card token '{card_token}' not found"
        )

    response = gateway.charge(
        gateway.GatewayScenario(token.scenario), plan["amount"], plan["currency"]
    )

    payment = models.Payment(
        id=ids.payment_id(),
        user_id=user_id,
        plan_id=plan_id,
        card_token=card_token,
        status=response.status,
        reason=response.reason,
        amount=plan["amount"],
        currency=plan["currency"],
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment, response
