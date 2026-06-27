from __future__ import annotations

from datetime import timedelta

from fastapi import HTTPException

from app.models.plan import BILLING_CYCLE_DAYS, PlanStatus
from app.models.subscription import Subscription, SubscriptionStatus
from app.repositories.customer_repository import CustomerRepository
from app.repositories.plan_repository import PlanRepository
from app.repositories.subscription_repository import SubscriptionRepository
from app.schemas.subscription import SubscriptionCreate


class SubscriptionService:
    def __init__(
        self,
        subscription_repo: SubscriptionRepository,
        customer_repo: CustomerRepository,
        plan_repo: PlanRepository,
    ) -> None:
        self.subscription_repo = subscription_repo
        self.customer_repo = customer_repo
        self.plan_repo = plan_repo

    def create_subscription(self, data: SubscriptionCreate) -> Subscription:
        customer = self.customer_repo.get_by_id(data.customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail=f"Customer {data.customer_id} not found.")

        plan = self.plan_repo.get_by_id(data.plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail=f"Plan {data.plan_id} not found.")

        # BR-3: Cannot subscribe to an inactive plan
        if plan.status == PlanStatus.inactive:
            raise HTTPException(status_code=400, detail=f"Plan {data.plan_id} is inactive and cannot be subscribed to.")

        # BR-4: No duplicate active subscriptions to the same plan
        existing = self.subscription_repo.get_active_by_customer_and_plan(data.customer_id, data.plan_id)
        if existing:
            raise HTTPException(
                status_code=409,
                detail=f"Customer {data.customer_id} already has an active subscription to plan {data.plan_id}.",
            )

        cycle_days = BILLING_CYCLE_DAYS[plan.billing_cycle]
        current_period_end = data.start_date + timedelta(days=cycle_days)
        return self.subscription_repo.create(
            customer_id=data.customer_id,
            plan_id=data.plan_id,
            start_date=data.start_date,
            current_period_end=current_period_end,
        )

    def list_subscriptions(self) -> list[Subscription]:
        return self.subscription_repo.list_all()

    def cancel_subscription(self, subscription_id: int) -> Subscription:
        subscription = self.subscription_repo.get_by_id(subscription_id)
        if not subscription:
            raise HTTPException(status_code=404, detail=f"Subscription {subscription_id} not found.")
        if subscription.status == SubscriptionStatus.cancelled:
            raise HTTPException(status_code=400, detail="Subscription is already cancelled.")
        return self.subscription_repo.cancel(subscription)
