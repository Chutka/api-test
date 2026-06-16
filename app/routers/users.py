"""User registration."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import ids, models
from ..database import get_db
from ..schemas import RegisterRequest, RegisterResponse

router = APIRouter(tags=["users"])


@router.post(
    "/users/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> RegisterResponse:
    """Register a new user.

    Field-level validation (lengths, letters-only names, email format) is done
    by the request model and returns 422. Email uniqueness is enforced here and
    returns 409.
    """
    existing = db.query(models.User).filter_by(email=payload.email).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    user = models.User(
        id=ids.user_id(),
        first_name=payload.first_name,
        last_name=payload.last_name,
        address=payload.address,
        email=payload.email,
        password=payload.password,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return RegisterResponse(user_id=user.id, created_at=user.created_at)
