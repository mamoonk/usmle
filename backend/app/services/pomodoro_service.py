from datetime import datetime, timedelta, timezone, date

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.study_tools import PomodoroSession


class PomodoroService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def start_session(
        self, user_id, focus_minutes: int = 25, break_minutes: int = 5
    ) -> PomodoroSession:
        session = PomodoroSession(
            user_id=user_id,
            focus_minutes=focus_minutes,
            break_minutes=break_minutes,
            completed_pomodoros=0,
            total_focus_minutes=0,
            started_at=datetime.now(timezone.utc),
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def complete_pomodoro(self, session_id) -> PomodoroSession | None:
        result = await self.db.execute(
            select(PomodoroSession).where(PomodoroSession.id == session_id)
        )
        session = result.scalar_one_or_none()
        if not session:
            return None
        session.completed_pomodoros += 1
        session.total_focus_minutes += session.focus_minutes
        await self.db.flush()
        return session

    async def end_session(self, session_id) -> PomodoroSession | None:
        result = await self.db.execute(
            select(PomodoroSession).where(PomodoroSession.id == session_id)
        )
        session = result.scalar_one_or_none()
        if not session:
            return None
        session.ended_at = datetime.now(timezone.utc)
        await self.db.flush()
        return session

    async def get_streak(self, user_id) -> int:
        result = await self.db.execute(
            select(func.date(PomodoroSession.started_at))
            .where(
                PomodoroSession.user_id == user_id,
                PomodoroSession.completed_pomodoros > 0,
            )
            .distinct()
            .order_by(func.date(PomodoroSession.started_at).desc())
        )
        dates = [row[0] for row in result.all()]
        if not dates:
            return 0
        streak = 0
        today = date.today()
        check = today
        for d in dates:
            if d == check:
                streak += 1
                check -= timedelta(days=1)
            elif d < check:
                break
        return streak

    async def get_weekly_stats(self, user_id) -> dict:
        seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
        result = await self.db.execute(
            select(
                func.date(PomodoroSession.started_at),
                func.sum(PomodoroSession.total_focus_minutes),
                func.count(PomodoroSession.id),
            )
            .where(
                PomodoroSession.user_id == user_id,
                PomodoroSession.started_at >= seven_days_ago,
            )
            .group_by(func.date(PomodoroSession.started_at))
            .order_by(func.date(PomodoroSession.started_at))
        )
        rows = result.all()
        daily = {}
        for row_date, focus_minutes, sessions_count in rows:
            daily[str(row_date)] = {
                "focus_minutes": focus_minutes,
                "sessions": sessions_count,
            }
        total = sum(r[1] for r in rows) if rows else 0
        return {
            "daily": daily,
            "total_focus_minutes": total,
        }
