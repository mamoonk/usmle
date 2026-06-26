import uuid
import math
from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.question import UserQuestionAttempt, Question
from app.models.user import User
from app.models.predictor import PredictionResult


class Step1Predictor:
    def predict(
        self,
        overall_accuracy: float,
        system_accuracies: dict[str, float],
        questions_attempted: int,
        days_until_test: int | None,
    ) -> dict:
        weak_areas = [
            system for system, acc in system_accuracies.items()
            if acc < 0.6
        ]

        pass_prob = self._sigmoid(
            overall_accuracy * 10 - 4 + questions_attempted / 200
        )
        pass_prob = round(max(0.0, min(100.0, pass_prob * 100)), 1)

        se = 1.96 * math.sqrt(
            (pass_prob / 100) * (1 - pass_prob / 100) / max(questions_attempted, 1)
        )
        low = round(max(0.0, pass_prob - se * 100), 1)
        high = round(min(100.0, pass_prob + se * 100), 1)

        questions_needed = max(0, 20 - questions_attempted)

        return {
            "pass_probability": pass_prob,
            "confidence_interval": [low, high],
            "questions_needed": questions_needed,
            "weak_areas": weak_areas,
        }

    @staticmethod
    def _sigmoid(x: float) -> float:
        return 1 / (1 + math.exp(-x))


class Step2CkPredictor:
    def predict(
        self,
        overall_accuracy: float,
        system_accuracies: dict[str, float],
        questions_attempted: int,
        days_until_test: int | None,
    ) -> dict:
        weak_areas = [
            system for system, acc in system_accuracies.items()
            if acc < 0.6
        ]

        raw_score = 150 + (overall_accuracy * 100) + (questions_attempted / 50)
        predicted_score = round(min(280.0, raw_score))

        margin = round(1.96 * (20 / max(questions_attempted, 1) ** 0.5))
        low = max(150, predicted_score - margin)
        high = min(280, predicted_score + margin)

        questions_needed = max(0, 20 - questions_attempted)

        return {
            "predicted_score": predicted_score,
            "confidence_interval": [low, high],
            "questions_needed": questions_needed,
            "weak_areas": weak_areas,
        }


class PredictorService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_prediction(self, user_id: uuid.UUID) -> dict:
        user = await self.db.get(User, user_id)
        if not user:
            raise ValueError("User not found")

        stats = await self._compute_stats(user_id)

        if stats["total_attempts"] < 20:
            return {
                "exam": user.target_exam,
                "has_data": False,
                "total_attempts": stats["total_attempts"],
            }

        if user.target_exam == "step_2_ck":
            predictor: Step1Predictor | Step2CkPredictor = Step2CkPredictor()
        else:
            predictor = Step1Predictor()

        prediction = predictor.predict(
            overall_accuracy=stats["overall_accuracy"],
            system_accuracies=stats["system_accuracies"],
            questions_attempted=stats["total_attempts"],
            days_until_test=stats.get("days_until_test"),
        )

        record = PredictionResult(
            user_id=user_id,
            exam=user.target_exam or "step_1",
            prediction_data=prediction,
        )
        self.db.add(record)

        return {
            "exam": user.target_exam or "step_1",
            "has_data": True,
            "total_attempts": stats["total_attempts"],
            "prediction": prediction,
        }

    async def _compute_stats(self, user_id: uuid.UUID) -> dict:
        total = await self.db.scalar(
            select(func.count()).select_from(UserQuestionAttempt).where(
                UserQuestionAttempt.user_id == user_id
            )
        )
        correct = await self.db.scalar(
            select(func.count()).select_from(UserQuestionAttempt).where(
                UserQuestionAttempt.user_id == user_id,
                UserQuestionAttempt.is_correct == True,
            )
        )

        total = total or 0
        correct = correct or 0
        overall_accuracy = correct / total if total > 0 else 0.0

        rows = await self.db.execute(
            select(
                Question.system,
                UserQuestionAttempt.is_correct,
            )
            .join(Question, UserQuestionAttempt.question_id == Question.id)
            .where(UserQuestionAttempt.user_id == user_id)
        )

        system_counts: dict[str, int] = {}
        system_correct: dict[str, int] = {}
        for system_val, is_correct in rows.all():
            system = system_val.value
            system_counts[system] = system_counts.get(system, 0) + 1
            if is_correct:
                system_correct[system] = system_correct.get(system, 0) + 1

        system_accuracies = {
            system: round(system_correct.get(system, 0) / count, 2)
            for system, count in system_counts.items()
        }

        return {
            "total_attempts": total,
            "correct_answers": correct,
            "overall_accuracy": overall_accuracy,
            "system_accuracies": system_accuracies,
        }
