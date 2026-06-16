"""Pydantic request/response models.

These drive request validation and the OpenAPI/Swagger schema. The validators
are intentionally strict so there are lots of negative scenarios to test.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

from pydantic import BaseModel, EmailStr, Field, field_validator

# --------------------------------------------------------------------------- #
# Plans
# --------------------------------------------------------------------------- #


class Plan(BaseModel):
    id: str
    name: str
    amount: int
    currency: str


# --------------------------------------------------------------------------- #
# Registration
# --------------------------------------------------------------------------- #

_LETTERS_ONLY = re.compile(r"^[A-Za-z]+$")


class RegisterRequest(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50, examples=["John"])
    last_name: str = Field(..., min_length=2, max_length=50, examples=["Smith"])
    address: str = Field(
        ..., min_length=5, max_length=200, examples=["221B Baker Street, London"]
    )
    email: EmailStr = Field(..., examples=["john.smith@test.com"])
    password: str = Field(..., min_length=8, max_length=64, examples=["password123"])

    @field_validator("first_name", "last_name")
    @classmethod
    def _letters_only(cls, value: str) -> str:
        if not _LETTERS_ONLY.fullmatch(value):
            raise ValueError("must contain letters only")
        return value


class RegisterResponse(BaseModel):
    user_id: str
    created_at: datetime


# --------------------------------------------------------------------------- #
# Auth
# --------------------------------------------------------------------------- #


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., examples=["john.smith@test.com"])
    password: str = Field(..., examples=["password123"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --------------------------------------------------------------------------- #
# Tokenization
# --------------------------------------------------------------------------- #

_DIGITS = re.compile(r"^\d+$")
_NAME = re.compile(r"^[A-Za-z]+(?:[ '-][A-Za-z]+)*$")


def luhn_valid(card_number: str) -> bool:
    """Return True if `card_number` (digits only) passes the Luhn checksum."""
    total = 0
    for index, char in enumerate(reversed(card_number)):
        digit = int(char)
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


class TokenizeRequest(BaseModel):
    card_number: str = Field(..., examples=["4111111111111111"])
    cvv: str = Field(..., examples=["123"])
    expiry_month: str = Field(..., examples=["12"])
    expiry_year: str = Field(..., examples=["2030"])
    cardholder_name: str = Field(..., examples=["John Smith"])

    @field_validator("card_number")
    @classmethod
    def _check_card_number(cls, value: str) -> str:
        digits = value.replace(" ", "")
        if not _DIGITS.fullmatch(digits):
            raise ValueError("card_number must contain digits only")
        if not 13 <= len(digits) <= 19:
            raise ValueError("card_number must be between 13 and 19 digits")
        if not luhn_valid(digits):
            raise ValueError("card_number fails the Luhn check")
        return digits

    @field_validator("cvv")
    @classmethod
    def _check_cvv(cls, value: str) -> str:
        if not _DIGITS.fullmatch(value) or not 3 <= len(value) <= 4:
            raise ValueError("cvv must be 3 or 4 digits")
        return value

    @field_validator("expiry_month")
    @classmethod
    def _check_month(cls, value: str) -> str:
        if not _DIGITS.fullmatch(value) or not 1 <= int(value) <= 12:
            raise ValueError("expiry_month must be 01-12")
        return value

    @field_validator("expiry_year")
    @classmethod
    def _check_year(cls, value: str) -> str:
        if not _DIGITS.fullmatch(value) or len(value) != 4:
            raise ValueError("expiry_year must be a 4-digit year")
        return value

    @field_validator("cardholder_name")
    @classmethod
    def _check_name(cls, value: str) -> str:
        stripped = value.strip()
        if not 2 <= len(stripped) <= 100 or not _NAME.fullmatch(stripped):
            raise ValueError("cardholder_name must be letters/spaces, 2-100 chars")
        return stripped

    def is_expired(self, now: datetime | None = None) -> bool:
        """True if the card's expiry month/year is in the past."""
        now = now or datetime.now(timezone.utc)
        year, month = int(self.expiry_year), int(self.expiry_month)
        return (year, month) < (now.year, now.month)


class TokenizeResponse(BaseModel):
    card_token: str


# --------------------------------------------------------------------------- #
# Payments / charges
# --------------------------------------------------------------------------- #


class ChargeRequest(BaseModel):
    user_id: str
    plan_id: str
    card_token: str


class ChargeResponse(BaseModel):
    status: str
    reason: str | None = None


class PaymentOut(BaseModel):
    id: str
    user_id: str
    plan_id: str
    status: str
    reason: str | None = None
    amount: int
    currency: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PaginatedPayments(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[PaymentOut]


# --------------------------------------------------------------------------- #
# Subscriptions
# --------------------------------------------------------------------------- #


class SubscriptionCreate(BaseModel):
    plan_id: str = Field(..., examples=["plan2"])
    card_token: str = Field(..., examples=["tok_abc123"])


class SubscriptionResponse(BaseModel):
    subscription_id: str
    payment_status: str
    plan_name: str
    amount: int
    currency: str


class SubscriptionOut(BaseModel):
    id: str
    plan_id: str
    plan_name: str
    amount: int
    currency: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --------------------------------------------------------------------------- #
# Profile
# --------------------------------------------------------------------------- #


class UserOut(BaseModel):
    id: str
    first_name: str
    last_name: str
    address: str
    email: EmailStr
    created_at: datetime

    model_config = {"from_attributes": True}


class ProfileResponse(BaseModel):
    user: UserOut
    subscription: SubscriptionOut | None
    payments: list[PaymentOut]
