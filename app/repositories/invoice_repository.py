from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.models.invoice import Invoice, InvoiceStatus


class InvoiceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        subscription_id: int,
        customer_id: int,
        amount_due: Decimal,
        currency: str,
        period_start: date,
        period_end: date,
        due_date: date,
    ) -> Invoice:
        invoice = Invoice(
            subscription_id=subscription_id,
            customer_id=customer_id,
            amount_due=amount_due,
            currency=currency,
            period_start=period_start,
            period_end=period_end,
            due_date=due_date,
        )
        self.db.add(invoice)
        self.db.commit()
        self.db.refresh(invoice)
        return invoice

    def get_by_id(self, invoice_id: int) -> Optional[Invoice]:
        return self.db.get(Invoice, invoice_id)

    def apply_payment(self, invoice: Invoice, amount: Decimal) -> Invoice:
        invoice.amount_paid = invoice.amount_paid + amount
        if invoice.amount_paid >= invoice.amount_due:
            invoice.status = InvoiceStatus.paid
        else:
            invoice.status = InvoiceStatus.partially_paid
        self.db.commit()
        self.db.refresh(invoice)
        return invoice
