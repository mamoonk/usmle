import uuid
import math
from collections import defaultdict

from sqlalchemy import select, func, cast, Integer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.question import (
    Question, UserQuestionAttempt, QuestionSystem, QuestionDiscipline,
)
from app.models.spaced_repetition import ReviewCard


class WeaknessService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_weaknesses(self, user_id: uuid.UUID) -> list[dict]:
        result = await self.db.execute(
            select(
                Question.system,
                Question.discipline,
                func.count(UserQuestionAttempt.id).label("total"),
                func.sum(
                    cast(UserQuestionAttempt.is_correct, Integer)
                ).label("correct"),
            )
            .join(Question, UserQuestionAttempt.question_id == Question.id)
            .where(UserQuestionAttempt.user_id == user_id)
            .group_by(Question.system, Question.discipline)
        )
        rows = result.all()

        weaknesses = []
        for row in rows:
            total = row.total or 0
            correct = row.correct or 0
            accuracy = correct / total if total > 0 else 0.0
            gap_score = (1 - accuracy) * math.log(total + 1)

            weaknesses.append({
                "system": row.system.value if hasattr(row.system, "value") else str(row.system),
                "discipline": row.discipline.value if hasattr(row.discipline, "value") else str(row.discipline),
                "accuracy": round(accuracy * 100, 1),
                "questions_attempted": total,
                "gap_score": round(gap_score, 4),
            })

        weaknesses.sort(key=lambda w: w["gap_score"], reverse=True)

        overall_result = await self.db.execute(
            select(
                func.count(UserQuestionAttempt.id),
                func.sum(cast(UserQuestionAttempt.is_correct, Integer)),
            ).where(UserQuestionAttempt.user_id == user_id)
        )
        overall_row = overall_result.one()
        overall_total = overall_row[0] or 0
        overall_correct = overall_row[1] or 0
        overall_accuracy = round((overall_correct / overall_total * 100), 1) if overall_total > 0 else 0.0

        return {
            "weaknesses": weaknesses,
            "overall_accuracy": overall_accuracy,
        }

    async def generate_review_cards(self, user_id: uuid.UUID, limit: int = 20) -> list[ReviewCard]:
        result = await self.db.execute(
            select(UserQuestionAttempt)
            .options(joinedload(UserQuestionAttempt.question).joinedload(Question.options))
            .options(joinedload(UserQuestionAttempt.question).joinedload(Question.explanation))
            .where(
                UserQuestionAttempt.user_id == user_id,
                UserQuestionAttempt.is_correct == False,
            )
            .order_by(UserQuestionAttempt.created_at.desc())
            .limit(limit)
        )
        attempts = result.unique().scalars().all()

        cards = []
        for attempt in attempts:
            question = attempt.question
            if not question:
                continue

            existing = await self.db.execute(
                select(ReviewCard).where(
                    ReviewCard.user_id == user_id,
                    ReviewCard.question_id == question.id,
                )
            )
            if existing.scalar_one_or_none():
                continue

            major_takeaway = ""
            if question.explanation:
                major_takeaway = question.explanation.major_takeaway

            card = ReviewCard(
                user_id=user_id,
                question_id=question.id,
                source_type="question",
                front_content=question.stem,
                back_content=major_takeaway or "Review this question again.",
                difficulty=5.0,
                stability=0.0,
                scheduled_days=1,
                next_review=None,
            )
            self.db.add(card)
            cards.append(card)

        await self.db.flush()
        return cards

    async def get_weakness_heatmap(self, user_id: uuid.UUID) -> dict:
        result = await self.db.execute(
            select(
                Question.system,
                Question.discipline,
                func.count(UserQuestionAttempt.id).label("total"),
                func.sum(
                    cast(UserQuestionAttempt.is_correct, Integer)
                ).label("correct"),
            )
            .join(Question, UserQuestionAttempt.question_id == Question.id)
            .where(UserQuestionAttempt.user_id == user_id)
            .group_by(Question.system, Question.discipline)
        )
        rows = result.all()

        systems_set = set()
        disciplines_set = set()
        matrix = {}

        for row in rows:
            system = row.system.value if hasattr(row.system, "value") else str(row.system)
            discipline = row.discipline.value if hasattr(row.discipline, "value") else str(row.discipline)
            total = row.total or 0
            correct = row.correct or 0
            accuracy = round((correct / total * 100), 1) if total > 0 else None

            systems_set.add(system)
            disciplines_set.add(discipline)
            matrix[(system, discipline)] = {
                "accuracy": accuracy,
                "questions_attempted": total,
            }

        systems = sorted(systems_set)
        disciplines = sorted(disciplines_set)

        cells = []
        for system in systems:
            for discipline in disciplines:
                data = matrix.get((system, discipline))
                if data:
                    acc = data["accuracy"]
                    if acc is None:
                        color = "#e5e5e5"
                    elif acc >= 80:
                        color = "#22c55e"
                    elif acc >= 60:
                        color = "#eab308"
                    elif acc >= 40:
                        color = "#f97316"
                    else:
                        color = "#ef4444"
                    cells.append({
                        "system": system,
                        "discipline": discipline,
                        "accuracy": acc,
                        "questions_attempted": data["questions_attempted"],
                        "color": color,
                    })
                else:
                    cells.append({
                        "system": system,
                        "discipline": discipline,
                        "accuracy": None,
                        "questions_attempted": 0,
                        "color": "#e5e5e5",
                    })

        return {
            "systems": systems,
            "disciplines": disciplines,
            "cells": cells,
        }
