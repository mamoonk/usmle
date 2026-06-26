import uuid
import math
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.spaced_repetition import ReviewCard, ReviewLog
from app.models.question import Question, QuestionExplanation


class FsrsService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.factor = 0.5  # FSRS learning rate

    async def schedule_card(
        self,
        user_id: uuid.UUID,
        front: str,
        back: str,
        question_id: uuid.UUID | None = None,
        source_type: str = "question",
    ) -> ReviewCard:
        card = ReviewCard(
            user_id=user_id,
            question_id=question_id,
            source_type=source_type,
            front_content=front,
            back_content=back,
            difficulty=5.0,
            stability=0.0,
            elapsed_days=0,
            scheduled_days=1,
            reps=0,
            review_count=0,
            next_review=datetime.now(timezone.utc),
        )
        self.db.add(card)
        await self.db.flush()
        return card

    async def review_card(self, card_id: uuid.UUID, rating: int, review_duration_ms: int | None = None) -> ReviewCard:
        result = await self.db.execute(
            select(ReviewCard).where(ReviewCard.id == card_id)
        )
        card = result.scalar_one_or_none()
        if not card:
            raise ValueError("Card not found")

        now = datetime.now(timezone.utc)
        if card.last_review:
            elapsed = (now - card.last_review).days
        else:
            elapsed = 0

        old_stability = card.stability if card.stability > 0 else 1.0

        if rating >= 3:
            new_stability = old_stability * math.exp(self.factor * (rating - 3))
        else:
            new_stability = old_stability * math.exp(self.factor * (rating - 3))

        new_stability = max(0.1, new_stability)

        new_difficulty = card.difficulty + (rating - 3) * 0.1
        new_difficulty = max(1.0, min(10.0, new_difficulty))

        scheduled_days = max(1, round(new_stability))

        log = ReviewLog(
            card_id=card.id,
            user_id=card.user_id,
            rating=rating,
            elapsed_days=float(elapsed),
            scheduled_days=scheduled_days,
            review_duration_ms=review_duration_ms,
            reviewed_at=now,
        )
        self.db.add(log)

        card.difficulty = new_difficulty
        card.stability = new_stability
        card.elapsed_days = elapsed
        card.scheduled_days = scheduled_days
        card.reps += 1
        card.review_count += 1
        card.last_review = now
        card.next_review = now + timedelta(days=scheduled_days)

        await self.db.flush()
        return card

    async def get_due_cards(self, user_id: uuid.UUID, limit: int = 20) -> list[ReviewCard]:
        now = datetime.now(timezone.utc)
        query = (
            select(ReviewCard)
            .where(
                ReviewCard.user_id == user_id,
                and_(
                    ReviewCard.next_review <= now,
                    ReviewCard.next_review.isnot(None),
                ),
            )
            .order_by(ReviewCard.next_review.asc())
            .limit(limit)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_card_stats(self, user_id: uuid.UUID) -> dict:
        now = datetime.now(timezone.utc)

        total = await self.db.scalar(
            select(func.count()).select_from(ReviewCard).where(ReviewCard.user_id == user_id)
        )

        due = await self.db.scalar(
            select(func.count()).select_from(ReviewCard).where(
                ReviewCard.user_id == user_id,
                ReviewCard.next_review <= now,
                ReviewCard.next_review.isnot(None),
            )
        )

        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        reviewed_today = await self.db.scalar(
            select(func.count()).select_from(ReviewLog).where(
                ReviewLog.user_id == user_id,
                ReviewLog.reviewed_at >= today_start,
            )
        )

        total_logs = await self.db.scalar(
            select(func.count()).select_from(ReviewLog).where(
                ReviewLog.user_id == user_id,
                ReviewLog.reviewed_at >= now - timedelta(days=30),
            )
        )
        correct_logs = await self.db.scalar(
            select(func.count()).select_from(ReviewLog).where(
                ReviewLog.user_id == user_id,
                ReviewLog.reviewed_at >= now - timedelta(days=30),
                ReviewLog.rating >= 3,
            )
        )
        retention = round((correct_logs / total_logs * 100), 1) if total_logs and total_logs > 0 else 0.0

        recent_logs = await self.db.execute(
            select(ReviewLog)
            .where(ReviewLog.user_id == user_id)
            .order_by(ReviewLog.reviewed_at.desc())
            .limit(100)
        )
        streak = 0
        if recent_logs:
            logs_list = list(recent_logs.scalars().all())
            if logs_list:
                check_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
                for log in logs_list:
                    log_date = log.reviewed_at.replace(hour=0, minute=0, second=0, microsecond=0)
                    if log_date == check_date:
                        continue
                    elif log_date == check_date - timedelta(days=1):
                        check_date = log_date
                        streak += 1
                    else:
                        break

        return {
            "total_cards": total or 0,
            "cards_due_today": due or 0,
            "cards_reviewed_today": reviewed_today or 0,
            "average_retention": retention,
            "streak": streak,
        }

    async def export_to_anki(self, user_id: uuid.UUID) -> dict:
        result = await self.db.execute(
            select(ReviewCard).where(ReviewCard.user_id == user_id)
        )
        cards = result.scalars().all()

        anki_cards = []
        for card in cards:
            anki_cards.append({
                "front": card.front_content,
                "back": card.back_content,
                "tags": f"usmle_{card.source_type}",
                "difficulty": card.difficulty,
                "stability": card.stability,
            })

        return {
            "cards": anki_cards,
            "format_note": (
                "Anki-compatible JSON export. "
                "Import using Anki's 'Import JSON' add-on or "
                "the built-in CSV import with appropriate headers."
            ),
        }

    async def import_from_anki(self, user_id: uuid.UUID, data: dict) -> list[ReviewCard]:
        imported = []
        for item in data.get("cards", []):
            card = ReviewCard(
                user_id=user_id,
                source_type="manual",
                front_content=item.get("front", ""),
                back_content=item.get("back", ""),
                difficulty=item.get("difficulty", 5.0),
                stability=item.get("stability", 0.0),
                scheduled_days=item.get("scheduled_days", 1),
                next_review=datetime.now(timezone.utc),
            )
            self.db.add(card)
            imported.append(card)

        await self.db.flush()
        return imported
