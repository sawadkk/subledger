from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models.subscription import Subscription, SubscriptionStatus


class SubscriptionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, customer_id: int, plan_id: int, start_date: date, current_period_end: date) -> Subscription:
        subscription = Subscription(
            customer_id=customer_id,
            plan_id=plan_id,
            start_date=start_date,
            current_period_start=start_date,
            current_period_end=current_period_end,
        )
        self.db.add(subscription)
        self.db.commit()
        self.db.refresh(subscription)
        return subscription

    def get_by_id(self, subscription_id: int) -> Optional[Subscription]:
        return self.db.get(Subscription, subscription_id)

    def get_active_by_customer_and_plan(self, customer_id: int, plan_id: int) -> Optional[Subscription]:
        return (
            self.db.query(Subscription)
            .filter(
                Subscription.customer_id == customer_id,
                Subscription.plan_id == plan_id,
                Subscription.status == SubscriptionStatus.active,
            )
            .first()
        )

    def list_all(self) -> list[Subscription]:
        return self.db.query(Subscription).order_by(Subscription.id).all()

    def list_by_customer(self, customer_id: int) -> list[Subscription]:
        return (
            self.db.query(Subscription)
            .filter(Subscription.customer_id == customer_id)
            .order_by(Subscription.id)
            .all()
        )

    def cancel(self, subscription: Subscription) -> Subscription:
        subscription.status = SubscriptionStatus.cancelled
        subscription.cancelled_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(subscription)
        return subscription
