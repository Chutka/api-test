"""Pydantic models — these drive request validation and the Swagger schema."""

from __future__ import annotations

from pydantic import BaseModel, Field


class User(BaseModel):
    id: int
    name: str
    email: str
    role: str = "user"


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, examples=["Katherine Johnson"])
    email: str = Field(..., examples=["katherine@example.com"])
    role: str = Field("user", examples=["user", "admin"])


class Product(BaseModel):
    id: int
    name: str
    price: float
    in_stock: bool


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, examples=["Webcam"])
    price: float = Field(..., gt=0, examples=[89.99])
    in_stock: bool = True


class LoginRequest(BaseModel):
    username: str = Field(..., examples=["demo"])
    password: str = Field(..., examples=["password"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class Message(BaseModel):
    message: str


class HealthResponse(BaseModel):
    status: str
    version: str
