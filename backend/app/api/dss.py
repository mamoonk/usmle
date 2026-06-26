from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.services.dss_service import DynamicStudySchedule
from app.schemas.dss import (
    GeneratePlanRequest,
    PlanResponse,
    AdjustPlanRequest,
    WeeklyScheduleResponse,
    DayPlan,
)

router = APIRouter(prefix="/dss", tags=["dss"])


@router.get("/plan", response_model=PlanResponse | None)
async def get_plan(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = DynamicStudySchedule(db)
    plan = await service.get_plan(user.id)
    if not plan:
        return None
    return PlanResponse(**plan)


@router.post("/plan/generate", response_model=PlanResponse)
async def generate_plan(
    body: GeneratePlanRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = DynamicStudySchedule(db)
    try:
        plan = await service.generate_plan(user.id, body.weekly_hours, body.target_score)
        return PlanResponse(**plan)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/plan/adjust", response_model=PlanResponse)
async def adjust_plan(
    body: AdjustPlanRequest | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = DynamicStudySchedule(db)
    try:
        plan = await service.adjust_plan(user.id, body.completed_hours if body else None)
        return PlanResponse(**plan)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/plan/weekly", response_model=WeeklyScheduleResponse)
async def get_weekly_schedule(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = DynamicStudySchedule(db)
    schedule = await service.get_weekly_schedule(user.id)
    return WeeklyScheduleResponse(**schedule)
