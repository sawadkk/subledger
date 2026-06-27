from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel

from app.models.subscription import SubscriptionStatus


class SubscriptionCreate(BaseModel):
    customer_id: int
    plan_id: int
    start_date: date


class SubscriptionResponse(BaseModel):
    id: int
    customer_id: int
    plan_id: int
    status: SubscriptionStatus
    start_date: date
    current_period_start: date
    current_period_end: date
    cancelled_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}
