from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

from app.models.invoice import InvoiceStatus


class GenerateInvoiceRequest(BaseModel):
    subscription_id: int
    due_date: date


class InvoiceResponse(BaseModel):
    id: int
    subscription_id: int
    customer_id: int
    amount_due: Decimal
    amount_paid: Decimal
    currency: str
    status: InvoiceStatus
    period_start: date
    period_end: date
    due_date: date
    created_at: datetime

    model_config = {"from_attributes": True}
