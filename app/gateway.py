"""Fake Worldpay payment gateway.

A self-contained module that mimics a real payment provider. It does not talk
to anything external — given a scenario (derived from the card used during
tokenization) it returns the corresponding provider-style response.

The application calls `charge()` internally from the payments/subscriptions
flows; testers never call this module directly, but they control its output by
choosing which test card to tokenize.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class GatewayScenario(str, Enum):
    """The set of behaviours the mock gateway can simulate."""

    AUTHORIZED = "AUTHORIZED"
    SETTLED = "SETTLED"
    DECLINED_INSUFFICIENT_FUNDS = "DECLINED_INSUFFICIENT_FUNDS"
    DECLINED_INVALID_CARD = "DECLINED_INVALID_CARD"
    FRAUD_SUSPECTED = "FRAUD_SUSPECTED"
    THREE_DS_REQUIRED = "THREE_DS_REQUIRED"
    TIMEOUT = "TIMEOUT"
    PROVIDER_ERROR = "PROVIDER_ERROR"
    DUPLICATE_TRANSACTION = "DUPLICATE_TRANSACTION"


# Gateway status codes (what a provider actually returns on the wire).
STATUS_AUTHORIZED = "AUTHORIZED"
STATUS_SETTLED = "SETTLED"
STATUS_DECLINED = "DECLINED"
STATUS_3DS_REQUIRED = "3DS_REQUIRED"
STATUS_TIMEOUT = "TIMEOUT"
STATUS_PROVIDER_ERROR = "PROVIDER_ERROR"
STATUS_DUPLICATE = "DUPLICATE_TRANSACTION"

#: Statuses that represent a usable, successful authorization/settlement.
SUCCESS_STATUSES = frozenset({STATUS_AUTHORIZED, STATUS_SETTLED})


@dataclass(frozen=True)
class GatewayResponse:
    """A provider-style response. `reason` is only set for declines."""

    status: str
    reason: str | None = None

    @property
    def is_success(self) -> bool:
        return self.status in SUCCESS_STATUSES


# Maps each scenario to the response the gateway emits.
_RESPONSES: dict[GatewayScenario, GatewayResponse] = {
    GatewayScenario.AUTHORIZED: GatewayResponse(STATUS_AUTHORIZED),
    GatewayScenario.SETTLED: GatewayResponse(STATUS_SETTLED),
    GatewayScenario.DECLINED_INSUFFICIENT_FUNDS: GatewayResponse(
        STATUS_DECLINED, "INSUFFICIENT_FUNDS"
    ),
    GatewayScenario.DECLINED_INVALID_CARD: GatewayResponse(
        STATUS_DECLINED, "INVALID_CARD"
    ),
    GatewayScenario.FRAUD_SUSPECTED: GatewayResponse(STATUS_DECLINED, "FRAUD_SUSPECTED"),
    GatewayScenario.THREE_DS_REQUIRED: GatewayResponse(STATUS_3DS_REQUIRED),
    GatewayScenario.TIMEOUT: GatewayResponse(STATUS_TIMEOUT),
    GatewayScenario.PROVIDER_ERROR: GatewayResponse(STATUS_PROVIDER_ERROR),
    GatewayScenario.DUPLICATE_TRANSACTION: GatewayResponse(STATUS_DUPLICATE),
}


def charge(scenario: GatewayScenario, amount: int, currency: str) -> GatewayResponse:
    """Simulate charging `amount` and return the provider's response.

    The outcome is fully determined by `scenario` (in turn determined by the
    test card), which keeps the flow deterministic and easy to assert on.
    """
    return _RESPONSES[scenario]
