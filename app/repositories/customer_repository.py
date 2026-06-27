from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.models.customer import Customer


class CustomerRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, name: str, email: str, company_name: Optional[str] = None) -> Customer:
        customer = Customer(name=name, email=email, company_name=company_name)
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self.db.get(Customer, customer_id)

    def get_by_email(self, email: str) -> Optional[Customer]:
        return self.db.query(Customer).filter(Customer.email == email).first()

    def list_all(self) -> list[Customer]:
        return self.db.query(Customer).order_by(Customer.id).all()
