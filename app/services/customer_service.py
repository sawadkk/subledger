from __future__ import annotations

from fastapi import HTTPException

from app.models.customer import Customer
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer import CustomerCreate


class CustomerService:
    def __init__(self, customer_repo: CustomerRepository) -> None:
        self.customer_repo = customer_repo

    def create_customer(self, data: CustomerCreate) -> Customer:
        # BR-2: Customer email must be unique
        if self.customer_repo.get_by_email(data.email):
            raise HTTPException(status_code=409, detail=f"Customer with email '{data.email}' already exists.")
        return self.customer_repo.create(name=data.name, email=data.email, company_name=data.company_name)

    def list_customers(self) -> list[Customer]:
        return self.customer_repo.list_all()

    def get_customer(self, customer_id: int) -> Customer:
        customer = self.customer_repo.get_by_id(customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found.")
        return customer
