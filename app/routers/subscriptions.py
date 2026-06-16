"""Subscription creation — the main business flow."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import gateway, ids, models, services
from ..data import PLANS
from ..database import get_db
from ..schemas import SubscriptionCreate, SubscriptionResponse
from ..security import require_user

router = APIRouter(tags=["subscriptions"])

# Non-success gateway statuses mapped to the HTTP code we surface.
_STATUS_TO_HTTP = {
    gateway.STATUS_DECLINED: status.HTTP_402_PAYMENT_REQUIRED,
    gateway.STATUS_3DS_REQUIRED: status.HTTP_402_PAYMENT_REQUIRED,
    gateway.STATUS_DUPLICATE: status.HTTP_409_CONFLICT,
    gateway.STATUS_TIMEOUT: status.HTTP_504_GATEWAY_TIMEOUT,
    gateway.STATUS_PROVIDER_ERROR: status.HTTP_502_BAD_GATEWAY,
}


@router.post(
    "/subscriptions",
    response_model=SubscriptionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_subscription(
    payload: SubscriptionCreate,
    user: models.User = Depends(require_user),
    db: Session = Depends(get_db),
) -> SubscriptionResponse:
    """Create a subscription for the authenticated user.

    Flow: validate plan/token -> call the mock gateway -> store the payment ->
    create the subscription only if the payment was authorized/settled.
    Failed payments are still recorded and surfaced via a status-specific HTTP
    error (402 declined/3DS, 409 duplicate, 502 provider error, 504 timeout).
    """
    plan = PLANS.get(payload.plan_id)
    if plan is None:
        raise HTTPException(
            status_code=404, detail=f"Plan '{payload.plan_id}' not found"
        )

    payment, response = services.process_charge(
        db, user.id, payload.plan_id, payload.card_token
    )

    if not response.is_success:
        http_status = _STATUS_TO_HTTP.get(response.status, 402)
        raise HTTPException(
            status_code=http_status,
            detail={"payment_status": response.status, "reason": response.reason},
        )

    subscription = models.Subscription(
        id=ids.subscription_id(),
        user_id=user.id,
        plan_id=plan["id"],
        plan_name=plan["name"],
        amount=plan["amount"],
        currency=plan["currency"],
        status="ACTIVE",
        payment_id=payment.id,
    )
    db.add(subscription)
    db.commit()

    return SubscriptionResponse(
        subscription_id=subscription.id,
        payment_status=response.status,
        plan_name=plan["name"],
        amount=plan["amount"],
        currency=plan["currency"],
    )
