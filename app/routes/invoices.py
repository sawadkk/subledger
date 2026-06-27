from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.ledger_repository import LedgerRepository
from app.repositories.subscription_repository import SubscriptionRepository
from app.schemas.invoice import GenerateInvoiceRequest, InvoiceResponse
from app.services.invoice_service import InvoiceService
from app.services.ledger_service import LedgerService

router = APIRouter(prefix="/invoices", tags=["invoices"])


def get_invoice_service(db: Session = Depends(get_db)) -> InvoiceService:
    return InvoiceService(
        invoice_repo=InvoiceRepository(db),
        subscription_repo=SubscriptionRepository(db),
        ledger_service=LedgerService(ledger_repo=LedgerRepository(db)),
    )


@router.post("/generate", response_model=InvoiceResponse, status_code=201)
def generate_invoice(body: GenerateInvoiceRequest, svc: InvoiceService = Depends(get_invoice_service)):
    return svc.generate_invoice(body)


@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: int, svc: InvoiceService = Depends(get_invoice_service)):
    return svc.get_invoice(invoice_id)
