import uuid
import math
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.dss import StudyPlan, StudyPlanLog
from app.services.weakness_service import WeaknessService


WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
ACTIVITY_TYPES = [
    {"type": "practice_questions", "label": "Practice Questions", "color": "blue", "allocation": 0.50},
    {"type": "card_review", "label": "Card Review", "color": "green", "allocation": 0.25},
    {"type": "courseware", "label": "Courseware Review", "color": "orange", "allocation": 0.25},
]


class DynamicStudySchedule:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_plan(
        self, user_id: uuid.UUID, weekly_hours: float, target_score: int | None = None
    ) -> dict:
        user = await self.db.get(User, user_id)
        if not user:
            raise ValueError("User not found")

        target_exam = user.target_exam or "step_1"
        test_date = user.test_date

        days_remaining = 365
        if test_date:
            now = datetime.now(timezone.utc)
            delta = test_date - now
            days_remaining = max(1, delta.days)

        weakness_service = WeaknessService(self.db)
        weak_data = await weakness_service.analyze_weaknesses(user_id)
        weak_areas = [w["system"] for w in weak_data["weaknesses"][:3]] if weak_data["weaknesses"] else []

        card_result = await self.db.execute(
            select(StudyPlan)
            .where(StudyPlan.user_id == user_id, StudyPlan.is_active == True)
            .order_by(desc(StudyPlan.created_at))
            .limit(1)
        )
        current_plan = card_result.scalar_one_or_none()
        if current_plan:
            current_plan.is_active = False

        daily_hours = min(weekly_hours / 7, 12)
        blocks_per_day = self._generate_daily_blocks(
            daily_hours, weak_areas, target_exam
        )

        today = datetime.now(timezone.utc)
        week_start = today - timedelta(days=today.weekday())
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)

        days = []
        for i in range(7):
            day_date = week_start + timedelta(days=i)
            day_total = sum(b["duration_minutes"] for b in blocks_per_day) / 60
            days.append({
                "day": WEEKDAYS[i],
                "date": day_date.isoformat(),
                "total_hours": round(day_total, 1),
                "blocks": blocks_per_day,
            })

        plan_data = {
            "exam": target_exam,
            "days_remaining": days_remaining,
            "target_score": target_score,
            "weak_areas": weak_areas,
            "daily_hours": round(daily_hours, 1),
            "days": days,
        }

        total_plan_hours = sum(d["total_hours"] for d in days)

        plan = StudyPlan(
            user_id=user_id,
            week_start=week_start,
            plan_data=plan_data,
            total_hours=round(total_plan_hours, 1),
            is_active=True,
        )
        self.db.add(plan)
        await self.db.flush()

        for day_data in days:
            log = StudyPlanLog(
                plan_id=plan.id,
                user_id=user_id,
                day=day_data["day"],
                planned_hours=day_data["total_hours"],
                completed=False,
                date=datetime.fromisoformat(day_data["date"]),
            )
            self.db.add(log)

        return {
            "id": str(plan.id),
            "week_start": week_start.isoformat(),
            "total_hours": plan.total_hours,
            "days": days,
        }

    def _generate_daily_blocks(
        self, daily_hours: float, weak_areas: list[str], target_exam: str
    ) -> list[dict]:
        total_minutes = int(daily_hours * 60)
        blocks = []

        if total_minutes <= 0:
            return blocks

        question_minutes = int(total_minutes * 0.50)
        review_minutes = int(total_minutes * 0.25)
        courseware_minutes = total_minutes - question_minutes - review_minutes

        current_minute = 0
        time_slot = 0

        if review_minutes > 0:
            blocks.append({
                "start_time": f"{8 + time_slot:02d}:00",
                "end_time": f"{8 + time_slot + math.ceil(review_minutes / 60):02d}:{review_minutes % 60:02d}" if review_minutes < 60 else f"{8 + time_slot + math.ceil(review_minutes / 60):02d}:00",
                "activity_type": "card_review",
                "system": None,
                "duration_minutes": review_minutes,
                "description": f"FSRS Spaced Repetition ({review_minutes} min)",
            })
            current_minute += review_minutes
            time_slot += math.ceil(review_minutes / 60)

        if question_minutes > 0:
            focus_system = weak_areas[0] if weak_areas else None
            blocks.append({
                "start_time": f"{8 + time_slot:02d}:00",
                "end_time": f"{8 + time_slot + math.ceil(question_minutes / 60):02d}:{question_minutes % 60:02d}" if question_minutes < 60 else f"{8 + time_slot + math.ceil(question_minutes / 60):02d}:00",
                "activity_type": "practice_questions",
                "system": focus_system,
                "duration_minutes": question_minutes,
                "description": f"Practice Questions{' (' + focus_system.replace('_', ' ').title() + ')' if focus_system else ''}",
            })
            current_minute += question_minutes
            time_slot += math.ceil(question_minutes / 60)

        if courseware_minutes > 0:
            blocks.append({
                "start_time": f"{8 + time_slot:02d}:00",
                "end_time": f"{8 + time_slot + math.ceil(courseware_minutes / 60):02d}:{courseware_minutes % 60:02d}" if courseware_minutes < 60 else f"{8 + time_slot + math.ceil(courseware_minutes / 60):02d}:00",
                "activity_type": "courseware",
                "system": weak_areas[1] if len(weak_areas) > 1 else None,
                "duration_minutes": courseware_minutes,
                "description": f"Courseware Review{' (' + weak_areas[1].replace('_', ' ').title() + ')' if len(weak_areas) > 1 else ''}",
            })

        return blocks

    async def get_plan(self, user_id: uuid.UUID) -> dict | None:
        result = await self.db.execute(
            select(StudyPlan)
            .where(StudyPlan.user_id == user_id, StudyPlan.is_active == True)
            .order_by(desc(StudyPlan.created_at))
            .limit(1)
        )
        plan = result.scalar_one_or_none()
        if not plan:
            return None

        days = plan.plan_data.get("days", [])
        return {
            "id": str(plan.id),
            "week_start": plan.week_start.isoformat(),
            "total_hours": plan.total_hours,
            "days": days,
        }

    async def adjust_plan(
        self, user_id: uuid.UUID, completed_hours: dict[str, float] | None = None
    ) -> dict:
        result = await self.db.execute(
            select(StudyPlan)
            .where(StudyPlan.user_id == user_id, StudyPlan.is_active == True)
            .order_by(desc(StudyPlan.created_at))
            .limit(1)
        )
        plan = result.scalar_one_or_none()
        if not plan:
            raise ValueError("No active study plan found. Generate one first.")

        days = plan.plan_data.get("days", [])

        if completed_hours:
            for day_data in days:
                day_name = day_data["day"]
                if day_name in completed_hours:
                    day_data["completed_hours"] = completed_hours[day_name]

            logs_result = await self.db.execute(
                select(StudyPlanLog).where(StudyPlanLog.plan_id == plan.id)
            )
            logs = logs_result.scalars().all()
            log_map = {log.day: log for log in logs}

            for day_name, hours in completed_hours.items():
                if day_name in log_map:
                    log_map[day_name].actual_hours = hours
                    log_map[day_name].completed = True

        total_planned = sum(d["total_hours"] for d in days)
        total_completed = sum(d.get("completed_hours", 0) for d in days)

        remaining = total_planned - total_completed
        if remaining > 0:
            remaining_days = [d for d in days if d.get("completed_hours", 0) < d["total_hours"]]
            if remaining_days:
                per_day = remaining / len(remaining_days)
                for d in remaining_days:
                    d["total_hours"] = round(per_day, 1)

        plan.plan_data["days"] = days
        plan.total_hours = round(sum(d["total_hours"] for d in days), 1)

        return {
            "id": str(plan.id),
            "week_start": plan.week_start.isoformat(),
            "total_hours": plan.total_hours,
            "days": days,
        }

    async def get_weekly_schedule(self, user_id: uuid.UUID) -> dict:
        plan = await self.get_plan(user_id)
        if not plan:
            return {
                "week_start": datetime.now(timezone.utc).isoformat(),
                "days": [],
                "total_hours": 0,
                "hours_remaining": 0,
                "hours_completed": 0,
            }

        days = plan["days"]
        total_hours = plan["total_hours"]
        hours_completed = sum(d.get("completed_hours", 0) for d in days)
        hours_remaining = total_hours - hours_completed

        return {
            "week_start": plan["week_start"],
            "days": days,
            "total_hours": total_hours,
            "hours_remaining": round(max(0, hours_remaining), 1),
            "hours_completed": round(hours_completed, 1),
        }
