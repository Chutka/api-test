"""GraphQL schema (Strawberry) exposed at /graphql.

Shares the same in-memory data as the REST endpoints so you can mutate via
REST and read via GraphQL (or vice versa) within a single server run.
"""

from __future__ import annotations

import strawberry

from . import data


@strawberry.type
class User:
    id: int
    name: str
    email: str
    role: str


@strawberry.type
class Product:
    id: int
    name: str
    price: float
    in_stock: bool


@strawberry.type
class Query:
    @strawberry.field
    def users(self) -> list[User]:
        return [User(**u) for u in data.USERS]

    @strawberry.field
    def user(self, id: int) -> User | None:
        match = next((u for u in data.USERS if u["id"] == id), None)
        return User(**match) if match else None

    @strawberry.field
    def products(self, in_stock: bool | None = None) -> list[Product]:
        items = data.PRODUCTS
        if in_stock is not None:
            items = [p for p in items if p["in_stock"] == in_stock]
        return [Product(**p) for p in items]


@strawberry.type
class Mutation:
    @strawberry.mutation
    def add_user(self, name: str, email: str, role: str = "user") -> User:
        record = {
            "id": data.next_user_id(),
            "name": name,
            "email": email,
            "role": role,
        }
        data.USERS.append(record)
        return User(**record)


schema = strawberry.Schema(query=Query, mutation=Mutation)
