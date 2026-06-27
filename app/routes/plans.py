from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories.plan_repository import PlanRepository
from app.schemas.plan import PlanCreate, PlanResponse, PlanUpdate
from app.services.plan_service import PlanService

router = APIRouter(prefix="/plans", tags=["plans"])


def get_plan_service(db: Session = Depends(get_db)) -> PlanService:
    return PlanService(plan_repo=PlanRepository(db))


@router.post("", response_model=PlanResponse, status_code=201)
def create_plan(body: PlanCreate, svc: PlanService = Depends(get_plan_service)):
    return svc.create_plan(body)


@router.get("", response_model=List[PlanResponse])
def list_plans(svc: PlanService = Depends(get_plan_service)):
    return svc.list_plans()


@router.patch("/{plan_id}", response_model=PlanResponse)
def update_plan(plan_id: int, body: PlanUpdate, svc: PlanService = Depends(get_plan_service)):
    return svc.update_plan(plan_id, body)
