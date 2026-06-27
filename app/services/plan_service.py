from __future__ import annotations

from fastapi import HTTPException

from app.models.plan import Plan
from app.repositories.plan_repository import PlanRepository
from app.schemas.plan import PlanCreate, PlanUpdate


class PlanService:
    def __init__(self, plan_repo: PlanRepository) -> None:
        self.plan_repo = plan_repo

    def create_plan(self, data: PlanCreate) -> Plan:
        return self.plan_repo.create(
            name=data.name,
            billing_cycle=data.billing_cycle,
            price=data.price,
            currency=data.currency,
            description=data.description,
        )

    def list_plans(self) -> list[Plan]:
        return self.plan_repo.list_all()

    def update_plan(self, plan_id: int, data: PlanUpdate) -> Plan:
        plan = self.plan_repo.get_by_id(plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail=f"Plan {plan_id} not found.")
        updates = {k: v for k, v in data.model_dump().items() if v is not None}
        return self.plan_repo.update(plan, **updates)
