"""Bearer-token auth.

Tokens are opaque random strings mapped to a user id in an in-memory store
(reset on restart). This keeps the auth flow realistic enough to test —
login issues a token, protected routes require it — without pulling in JWT
machinery.
"""

from __future__ import annotations

import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from . import models
from .database import get_db

# token -> user_id
_TOKENS: dict[str, str] = {}

bearer_scheme = HTTPBearer(auto_error=True)


def issue_token(user_id: str) -> str:
    """Create and remember a new bearer token for a user."""
    token = "tkn_" + secrets.token_hex(24)
    _TOKENS[token] = user_id
    return token


def require_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    """Resolve the bearer token to a User, or raise 401."""
    user_id = _TOKENS.get(credentials.credentials)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.get(models.User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
