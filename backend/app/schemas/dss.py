from datetime import datetime

from pydantic import BaseModel


class DayBlock(BaseModel):
    start_time: str
    end_time: str
    activity_type: str
    system: str | None = None
    duration_minutes: int
    description: str


class DayPlan(BaseModel):
    day: str
    date: str
    total_hours: float
    blocks: list[DayBlock]


class GeneratePlanRequest(BaseModel):
    weekly_hours: float
    target_score: int | None = None


class PlanResponse(BaseModel):
    id: str
    week_start: str
    total_hours: float
    days: list[DayPlan]


class AdjustPlanRequest(BaseModel):
    completed_hours: dict[str, float] | None = None


class WeeklyScheduleResponse(BaseModel):
    week_start: str
    days: list[DayPlan]
    total_hours: float
    hours_remaining: float
    hours_completed: float
