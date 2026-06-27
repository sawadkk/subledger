from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories.customer_repository import CustomerRepository
from app.repositories.plan_repository import PlanRepository
from app.repositories.subscription_repository import SubscriptionRepository
from app.schemas.subscription import SubscriptionCreate, SubscriptionResponse
from app.services.subscription_service import SubscriptionService

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


def get_subscription_service(db: Session = Depends(get_db)) -> SubscriptionService:
    return SubscriptionService(
        subscription_repo=SubscriptionRepository(db),
        customer_repo=CustomerRepository(db),
        plan_repo=PlanRepository(db),
    )


@router.post("", response_model=SubscriptionResponse, status_code=201)
def create_subscription(body: SubscriptionCreate, svc: SubscriptionService = Depends(get_subscription_service)):
    return svc.create_subscription(body)


@router.get("", response_model=List[SubscriptionResponse])
def list_subscriptions(svc: SubscriptionService = Depends(get_subscription_service)):
    return svc.list_subscriptions()


@router.patch("/{subscription_id}/cancel", response_model=SubscriptionResponse)
def cancel_subscription(subscription_id: int, svc: SubscriptionService = Depends(get_subscription_service)):
    return svc.cancel_subscription(subscription_id)
