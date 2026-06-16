"""Protected user profile endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..schemas import ProfileResponse
from ..security import require_user

router = APIRouter(tags=["profile"])


@router.get("/profile", response_model=ProfileResponse)
def get_profile(
    user: models.User = Depends(require_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    """Return the authenticated user with their latest subscription and payments."""
    subscription = (
        db.query(models.Subscription)
        .filter_by(user_id=user.id)
        .order_by(models.Subscription.created_at.desc())
        .first()
    )
    payments = (
        db.query(models.Payment)
        .filter_by(user_id=user.id)
        .order_by(models.Payment.created_at.desc())
        .all()
    )
    return ProfileResponse(user=user, subscription=subscription, payments=payments)
