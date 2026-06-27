from __future__ import annotations

from fastapi import HTTPException

from app.models.invoice import Invoice
from app.models.subscription import SubscriptionStatus
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.subscription_repository import SubscriptionRepository
from app.schemas.invoice import GenerateInvoiceRequest
from app.services.ledger_service import LedgerService


class InvoiceService:
    def __init__(
        self,
        invoice_repo: InvoiceRepository,
        subscription_repo: SubscriptionRepository,
        ledger_service: LedgerService,
    ) -> None:
        self.invoice_repo = invoice_repo
        self.subscription_repo = subscription_repo
        self.ledger_service = ledger_service

    def generate_invoice(self, data: GenerateInvoiceRequest) -> Invoice:
        subscription = self.subscription_repo.get_by_id(data.subscription_id)
        if not subscription:
            raise HTTPException(status_code=404, detail=f"Subscription {data.subscription_id} not found.")

        if subscription.status != SubscriptionStatus.active:
            raise HTTPException(status_code=400, detail="Invoices can only be generated for active subscriptions.")

        # BR-5: amount_due comes from plan price at time of generation
        plan = subscription.plan
        invoice = self.invoice_repo.create(
            subscription_id=subscription.id,
            customer_id=subscription.customer_id,
            amount_due=plan.price,
            currency=plan.currency,
            period_start=subscription.current_period_start,
            period_end=subscription.current_period_end,
            due_date=data.due_date,
        )

        self.ledger_service.record_invoice_created(
            customer_id=subscription.customer_id,
            invoice_id=invoice.id,
            amount=plan.price,
            currency=plan.currency,
        )
        return invoice

    def get_invoice(self, invoice_id: int) -> Invoice:
        invoice = self.invoice_repo.get_by_id(invoice_id)
        if not invoice:
            raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found.")
        return invoice
