"""In-memory sample data used across REST and GraphQL endpoints.

Kept deliberately tiny and mutable so the API behaves like a real (if toy)
backend: POSTs append, DELETEs remove, etc. Restarting the server resets it.
"""

from __future__ import annotations

from itertools import count

# Auto-incrementing id generators (start past the seed data).
_user_ids = count(4)
_product_ids = count(4)

USERS: list[dict] = [
    {"id": 1, "name": "Ada Lovelace", "email": "ada@example.com", "role": "admin"},
    {"id": 2, "name": "Alan Turing", "email": "alan@example.com", "role": "user"},
    {"id": 3, "name": "Grace Hopper", "email": "grace@example.com", "role": "user"},
]

PRODUCTS: list[dict] = [
    {"id": 1, "name": "Keyboard", "price": 49.99, "in_stock": True},
    {"id": 2, "name": "Mouse", "price": 24.50, "in_stock": True},
    {"id": 3, "name": "Monitor", "price": 199.00, "in_stock": False},
]

# A single demo token. In a real app this would come from a login flow.
VALID_TOKEN = "secret-token-123"


def next_user_id() -> int:
    return next(_user_ids)


def next_product_id() -> int:
    return next(_product_ids)
