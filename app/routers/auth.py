"""Login endpoint with invalid-password, user-not-found and locked scenarios."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models
from ..config import settings
from ..database import get_db
from ..schemas import LoginRequest, TokenResponse
from ..security import issue_token

router = APIRouter(tags=["auth"])


@router.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Authenticate and return a bearer token.

    Scenarios:
      * user not found       -> 404
      * account locked       -> 423
      * invalid password     -> 401 (locks after `MAX_FAILED_LOGINS` attempts)
    """
    user = db.query(models.User).filter_by(email=payload.email).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    if user.locked:
        raise HTTPException(
            status_code=status.HTTP_423_LOCKED,
            detail="Account is locked due to too many failed login attempts",
        )

    if user.password != payload.password:
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= settings.max_failed_logins:
            user.locked = True
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid password")

    # Successful login: reset the failure counter and issue a token.
    user.failed_login_attempts = 0
    db.commit()
    return TokenResponse(access_token=issue_token(user.id))
