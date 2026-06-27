from __future__ import annotations

from decimal import Decimal
from typing import List, Optional

from app.models.ledger_entry import EntryType, LedgerEntry
from app.repositories.ledger_repository import LedgerRepository


class LedgerService:
    def __init__(self, ledger_repo: LedgerRepository) -> None:
        self.ledger_repo = ledger_repo

    def record_invoice_created(self, customer_id: int, invoice_id: int, amount: Decimal, currency: str) -> LedgerEntry:
        return self.ledger_repo.append(
            customer_id=customer_id,
            entry_type=EntryType.invoice_created,
            amount=amount,
            currency=currency,
            reference_id=f"invoice:{invoice_id}",
            description=f"Invoice #{invoice_id} created",
            invoice_id=invoice_id,
        )

    def record_payment_success(
        self,
        customer_id: int,
        invoice_id: int,
        payment_attempt_id: int,
        amount: Decimal,
        currency: str,
    ) -> LedgerEntry:
        return self.ledger_repo.append(
            customer_id=customer_id,
            entry_type=EntryType.payment_success,
            amount=amount,
            currency=currency,
            reference_id=f"payment_attempt:{payment_attempt_id}",
            description=f"Payment of {amount} {currency} recorded against invoice #{invoice_id}",
            invoice_id=invoice_id,
        )

    def record_payment_failure(
        self,
        customer_id: int,
        invoice_id: int,
        payment_attempt_id: int,
        amount: Decimal,
        currency: str,
        reason: Optional[str],
    ) -> LedgerEntry:
        return self.ledger_repo.append(
            customer_id=customer_id,
            entry_type=EntryType.payment_failure,
            amount=amount,
            currency=currency,
            reference_id=f"payment_attempt:{payment_attempt_id}",
            description=f"Failed payment of {amount} {currency} against invoice #{invoice_id}: {reason or 'no reason provided'}",
            invoice_id=invoice_id,
        )

    def get_customer_ledger(self, customer_id: int) -> List[LedgerEntry]:
        return self.ledger_repo.list_by_customer(customer_id)
