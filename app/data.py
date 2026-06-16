"""Static reference data: subscription plans and gateway test cards.

Plans are predefined (not stored in the database). Test cards map a card number
to a simulated payment-gateway scenario so you can deterministically trigger any
outcome from the mock Worldpay gateway.
"""

from __future__ import annotations

from .gateway import GatewayScenario

# --------------------------------------------------------------------------- #
# Subscription plans
# --------------------------------------------------------------------------- #

PLANS: dict[str, dict] = {
    "plan1": {"id": "plan1", "name": "plan1", "amount": 10, "currency": "USD"},
    "plan2": {"id": "plan2", "name": "plan2", "amount": 50, "currency": "USD"},
    "plan3": {"id": "plan3", "name": "plan3", "amount": 100, "currency": "USD"},
}


# --------------------------------------------------------------------------- #
# Test cards
# --------------------------------------------------------------------------- #
# Every number below is Luhn-valid so it passes tokenization. The mapped
# scenario then drives the mock gateway's response at charge time.

TEST_CARDS: dict[str, GatewayScenario] = {
    "4111111111111111": GatewayScenario.SETTLED,
    "5555555555554444": GatewayScenario.SETTLED,
    "378282246310005": GatewayScenario.SETTLED,
    "4242424242424242": GatewayScenario.AUTHORIZED,
    "5105105105105100": GatewayScenario.AUTHORIZED,
    "4000000000000002": GatewayScenario.DECLINED_INSUFFICIENT_FUNDS,
    "4000000000000127": GatewayScenario.DECLINED_INVALID_CARD,
    "4000000000000069": GatewayScenario.FRAUD_SUSPECTED,
    "4000000000003220": GatewayScenario.THREE_DS_REQUIRED,
    "4000000000000259": GatewayScenario.TIMEOUT,
    "4000000000000119": GatewayScenario.PROVIDER_ERROR,
    "4000000000009995": GatewayScenario.DUPLICATE_TRANSACTION,
}

#: Any Luhn-valid card not listed above falls back to this scenario.
DEFAULT_SCENARIO = GatewayScenario.SETTLED


def scenario_for_card(card_number: str) -> GatewayScenario:
    """Return the gateway scenario a (digits-only) card number maps to."""
    return TEST_CARDS.get(card_number, DEFAULT_SCENARIO)
