from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from app.models.invoice import Invoice
    from app.models.ledger_entry import LedgerEntry
    from app.models.subscription import Subscription


class CustomerStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[CustomerStatus] = mapped_column(Enum(CustomerStatus), default=CustomerStatus.active, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    subscriptions: Mapped[List[Subscription]] = relationship(back_populates="customer")
    invoices: Mapped[List[Invoice]] = relationship(back_populates="customer")
    ledger_entries: Mapped[List[LedgerEntry]] = relationship(back_populates="customer")
