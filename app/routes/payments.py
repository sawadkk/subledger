from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.ledger_repository import LedgerRepository
from app.repositories.payment_attempt_repository import PaymentAttemptRepository
from app.schemas.payment_attempt import PaymentAttemptCreate, PaymentAttemptResponse
from app.services.ledger_service import LedgerService
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["payments"])


def get_payment_service(db: Session = Depends(get_db)) -> PaymentService:
    return PaymentService(
        payment_repo=PaymentAttemptRepository(db),
        invoice_repo=InvoiceRepository(db),
        ledger_service=LedgerService(ledger_repo=LedgerRepository(db)),
    )


@router.post("/record", response_model=PaymentAttemptResponse, status_code=201)
def record_payment(body: PaymentAttemptCreate, svc: PaymentService = Depends(get_payment_service)):
    return svc.record_payment(body)
