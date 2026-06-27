from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr

from app.models.customer import CustomerStatus


class CustomerCreate(BaseModel):
    name: str
    email: EmailStr
    company_name: Optional[str] = None


class CustomerResponse(BaseModel):
    id: int
    name: str
    email: str
    company_name: Optional[str]
    status: CustomerStatus
    created_at: datetime

    model_config = {"from_attributes": True}
