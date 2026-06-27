from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories.customer_repository import CustomerRepository
from app.repositories.ledger_repository import LedgerRepository
from app.schemas.customer import CustomerCreate, CustomerResponse
from app.schemas.ledger_entry import LedgerEntryResponse
from app.services.customer_service import CustomerService
from app.services.ledger_service import LedgerService

router = APIRouter(prefix="/customers", tags=["customers"])


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    return CustomerService(customer_repo=CustomerRepository(db))


def get_ledger_service(db: Session = Depends(get_db)) -> LedgerService:
    return LedgerService(ledger_repo=LedgerRepository(db))


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(body: CustomerCreate, svc: CustomerService = Depends(get_customer_service)):
    return svc.create_customer(body)


@router.get("", response_model=List[CustomerResponse])
def list_customers(svc: CustomerService = Depends(get_customer_service)):
    return svc.list_customers()


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, svc: CustomerService = Depends(get_customer_service)):
    return svc.get_customer(customer_id)


@router.get("/{customer_id}/ledger", response_model=List[LedgerEntryResponse])
def get_customer_ledger(customer_id: int, svc: LedgerService = Depends(get_ledger_service)):
    return svc.get_customer_ledger(customer_id)
