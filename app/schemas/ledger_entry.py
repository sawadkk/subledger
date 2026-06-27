from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel

from app.models.ledger_entry import EntryType


class LedgerEntryResponse(BaseModel):
    id: int
    customer_id: int
    invoice_id: Optional[int]
    entry_type: EntryType
    amount: Decimal
    currency: str
    reference_id: str
    description: str
    created_at: datetime

    model_config = {"from_attributes": True}
