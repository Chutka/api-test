"""Subscription plan endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ..data import PLANS
from ..schemas import Plan

router = APIRouter(tags=["plans"])


@router.get("/plans", response_model=list[Plan])
def list_plans() -> list[dict]:
    """Return all predefined subscription plans."""
    return list(PLANS.values())


@router.get("/plans/{plan_id}", response_model=Plan)
def get_plan(plan_id: str) -> dict:
    """Return a single plan by id, or 404 if it does not exist."""
    plan = PLANS.get(plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail=f"Plan '{plan_id}' not found")
    return plan
