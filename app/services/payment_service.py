from __future__ import annotations

from fastapi import HTTPException

from app.models.invoice import InvoiceStatus
from app.models.payment_attempt import PaymentAttempt, PaymentStatus
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.payment_attempt_repository import PaymentAttemptRepository
from app.schemas.payment_attempt import PaymentAttemptCreate
from app.services.ledger_service import LedgerService


class PaymentService:
    def __init__(
        self,
        payment_repo: PaymentAttemptRepository,
        invoice_repo: InvoiceRepository,
        ledger_service: LedgerService,
    ) -> None:
        self.payment_repo = payment_repo
        self.invoice_repo = invoice_repo
        self.ledger_service = ledger_service

    def record_payment(self, data: PaymentAttemptCreate) -> PaymentAttempt:
        invoice = self.invoice_repo.get_by_id(data.invoice_id)
        if not invoice:
            raise HTTPException(status_code=404, detail=f"Invoice {data.invoice_id} not found.")

        if invoice.status == InvoiceStatus.void:
            raise HTTPException(status_code=400, detail="Cannot record payment against a void invoice.")

        if data.status == PaymentStatus.success:
            # BR-6: Successful payment cannot exceed remaining unpaid amount
            remaining = invoice.amount_due - invoice.amount_paid
            if data.amount > remaining:
                raise HTTPException(
                    status_code=400,
                    detail=f"Payment amount {data.amount} exceeds remaining balance {remaining}.",
                )

        attempt = self.payment_repo.create(
            invoice_id=data.invoice_id,
            amount=data.amount,
            currency=data.currency,
            status=data.status,
            provider_reference=data.provider_reference,
            failure_reason=data.failure_reason,
        )

        if data.status == PaymentStatus.success:
            # BR-7: Update invoice status; BR-8: failed payments do not increase amount_paid
            self.invoice_repo.apply_payment(invoice, data.amount)
            self.ledger_service.record_payment_success(
                customer_id=invoice.customer_id,
                invoice_id=invoice.id,
                payment_attempt_id=attempt.id,
                amount=data.amount,
                currency=data.currency,
            )
        else:
            self.ledger_service.record_payment_failure(
                customer_id=invoice.customer_id,
                invoice_id=invoice.id,
                payment_attempt_id=attempt.id,
                amount=data.amount,
                currency=data.currency,
                reason=data.failure_reason,
            )

        return attempt
