from __future__ import annotations

from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.models.plan import BillingCycle, Plan, PlanStatus


class PlanRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, name: str, billing_cycle: BillingCycle, price: Decimal, currency: str, description: Optional[str] = None) -> Plan:
        plan = Plan(name=name, billing_cycle=billing_cycle, price=price, currency=currency, description=description)
        self.db.add(plan)
        self.db.commit()
        self.db.refresh(plan)
        return plan

    def get_by_id(self, plan_id: int) -> Optional[Plan]:
        return self.db.get(Plan, plan_id)

    def list_all(self) -> list[Plan]:
        return self.db.query(Plan).order_by(Plan.id).all()

    def update(self, plan: Plan, **kwargs) -> Plan:
        for field, value in kwargs.items():
            if value is not None:
                setattr(plan, field, value)
        self.db.commit()
        self.db.refresh(plan)
        return plan
