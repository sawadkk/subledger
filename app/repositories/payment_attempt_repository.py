from __future__ import annotations

from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.models.payment_attempt import PaymentAttempt, PaymentStatus


class PaymentAttemptRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        invoice_id: int,
        amount: Decimal,
        currency: str,
        status: PaymentStatus,
        provider_reference: str,
        failure_reason: Optional[str] = None,
    ) -> PaymentAttempt:
        attempt = PaymentAttempt(
            invoice_id=invoice_id,
            amount=amount,
            currency=currency,
            status=status,
            provider_reference=provider_reference,
            failure_reason=failure_reason,
        )
        self.db.add(attempt)
        self.db.commit()
        self.db.refresh(attempt)
        return attempt
