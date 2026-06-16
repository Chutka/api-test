"""Card tokenization, direct charges, and payment history."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from .. import ids, models, services
from ..database import get_db
from ..data import scenario_for_card
from ..schemas import (
    ChargeRequest,
    ChargeResponse,
    PaginatedPayments,
    TokenizeRequest,
    TokenizeResponse,
)
from ..security import require_user

router = APIRouter(tags=["payments"])

# Card brand by leading digit (good enough for a training app).
_BRANDS = {"3": "AMEX", "4": "VISA", "5": "MASTERCARD", "6": "DISCOVER"}


@router.post(
    "/payments/tokenize",
    response_model=TokenizeResponse,
    status_code=status.HTTP_201_CREATED,
)
def tokenize(payload: TokenizeRequest, db: Session = Depends(get_db)) -> TokenizeResponse:
    """Exchange raw card data for a token.

    The card number and CVV are **not** stored — only a token, the last four
    digits, the brand and the simulated gateway scenario. Field validation
    (length, Luhn, CVV, name) returns 422; an expired card returns 422 too.
    """
    if payload.is_expired():
        raise HTTPException(status_code=422, detail="Card has expired")

    token = models.CardToken(
        token=ids.card_token(),
        last4=payload.card_number[-4:],
        brand=_BRANDS.get(payload.card_number[0], "UNKNOWN"),
        cardholder_name=payload.cardholder_name,
        expiry_month=payload.expiry_month,
        expiry_year=payload.expiry_year,
        scenario=scenario_for_card(payload.card_number).value,
    )
    db.add(token)
    db.commit()
    return TokenizeResponse(card_token=token.token)


@router.post("/payments/charge", response_model=ChargeResponse)
def charge(payload: ChargeRequest, db: Session = Depends(get_db)) -> ChargeResponse:
    """Charge a tokenized card via the mock gateway and store the result.

    Always returns 200 with the gateway's status/reason (including declines).
    Use `POST /subscriptions` for the full purchase flow with status-aware
    HTTP codes.
    """
    payment, response = services.process_charge(
        db, payload.user_id, payload.plan_id, payload.card_token
    )
    return ChargeResponse(status=response.status, reason=response.reason)


@router.get("/payments", response_model=PaginatedPayments)
def list_payments(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    _: models.User = Depends(require_user),
    db: Session = Depends(get_db),
) -> PaginatedPayments:
    """Return all payments, paginated. Requires a bearer token."""
    total = db.query(models.Payment).count()
    items = (
        db.query(models.Payment)
        .order_by(models.Payment.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return PaginatedPayments(total=total, limit=limit, offset=offset, items=items)
