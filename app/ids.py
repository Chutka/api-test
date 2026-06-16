"""Prefixed-id helpers, so ids are readable and self-describing in payloads."""

from __future__ import annotations

import uuid


def _new(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:24]}"


def user_id() -> str:
    return _new("usr")


def payment_id() -> str:
    return _new("pay")


def subscription_id() -> str:
    return _new("sub")


def card_token() -> str:
    return _new("tok")
