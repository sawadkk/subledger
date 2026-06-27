from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.models.plan import BillingCycle, PlanStatus


class PlanCreate(BaseModel):
    name: str
    description: Optional[str] = None
    billing_cycle: BillingCycle
    price: Decimal = Field(gt=0, decimal_places=2)
    currency: str = "USD"


class PlanUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    billing_cycle: Optional[BillingCycle] = None
    price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    currency: Optional[str] = None
    status: Optional[PlanStatus] = None


class PlanResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    billing_cycle: BillingCycle
    price: Decimal
    currency: str
    status: PlanStatus
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
