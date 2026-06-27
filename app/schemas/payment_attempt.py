from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.models.payment_attempt import PaymentStatus


class PaymentAttemptCreate(BaseModel):
    invoice_id: int
    amount: Decimal = Field(gt=0, decimal_places=2)
    currency: str
    status: PaymentStatus
    provider_reference: str
    failure_reason: Optional[str] = None


class PaymentAttemptResponse(BaseModel):
    id: int
    invoice_id: int
    amount: Decimal
    currency: str
    status: PaymentStatus
    provider_reference: str
    failure_reason: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
