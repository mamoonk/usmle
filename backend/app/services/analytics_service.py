import uuid
import math
from collections import defaultdict
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, func, cast, Integer
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.question import UserQuestionAttempt, Question


class AnalyticsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_peer_comparison(self, user_id: uuid.UUID) -> dict:
        user = await self.db.get(User, user_id)
        if not user:
            raise ValueError("User not found")

        target_exam = user.target_exam or "step_1"

        user_stats = await self._compute_user_stats(user_id)
        peer_stats = await self._compute_peer_stats(target_exam)

        comparisons = []

        if user_stats["total_attempts"] > 0:
            accuracy_percentile = self._calculate_percentile(
                user_stats["accuracy"], peer_stats["accuracies"]
            )
            comparisons.append({
                "metric": "Accuracy",
                "user_value": round(user_stats["accuracy"] * 100, 1),
                "peer_average": round(peer_stats["avg_accuracy"] * 100, 1),
                "percentile": accuracy_percentile,
                "best": round(peer_stats["max_accuracy"] * 100, 1),
            })

        questions_percentile = self._calculate_percentile(
            user_stats["total_attempts"], peer_stats["question_counts"]
        )
        comparisons.append({
            "metric": "Questions Completed",
            "user_value": user_stats["total_attempts"],
            "peer_average": round(peer_stats["avg_questions"], 1),
            "percentile": questions_percentile,
            "best": peer_stats["max_questions"],
        })

        if target_exam == "step_2_ck":
            user_score = 150 + (user_stats["accuracy"] * 100) + (user_stats["total_attempts"] / 50)
            user_score = round(min(280, user_score))
            peer_scores = [
                150 + (acc * 100) + (count / 50)
                for acc, count in zip(peer_stats["accuracies"], peer_stats["question_counts"])
            ]
            peer_scores = [min(280, s) for s in peer_scores]
            score_percentile = self._calculate_percentile(user_score, peer_scores)

            comparisons.append({
                "metric": "Predicted Score",
                "user_value": user_score,
                "peer_average": round(sum(peer_scores) / len(peer_scores), 1) if peer_scores else 0,
                "percentile": score_percentile,
                "best": max(peer_scores) if peer_scores else 280,
            })
        else:
            pass_prob = self._sigmoid(user_stats["accuracy"] * 10 - 4 + user_stats["total_attempts"] / 200)
            pass_prob = round(max(0.0, min(100.0, pass_prob * 100)), 1)
            peer_probs = [
                self._sigmoid(acc * 10 - 4 + count / 200) * 100
                for acc, count in zip(peer_stats["accuracies"], peer_stats["question_counts"])
            ]
            prob_percentile = self._calculate_percentile(pass_prob, peer_probs)

            comparisons.append({
                "metric": "Pass Probability",
                "user_value": pass_prob,
                "peer_average": round(sum(peer_probs) / len(peer_probs), 1) if peer_probs else 0,
                "percentile": prob_percentile,
                "best": round(max(peer_probs), 1) if peer_probs else 100,
            })

        return {
            "exam": target_exam,
            "comparisons": comparisons,
        }

    async def get_performance_trends(self, user_id: uuid.UUID) -> dict:
        now = datetime.now(timezone.utc)
        twelve_weeks_ago = now - timedelta(weeks=12)

        result = await self.db.execute(
            select(
                Question.system,
                UserQuestionAttempt.is_correct,
                UserQuestionAttempt.created_at,
            )
            .join(Question, UserQuestionAttempt.question_id == Question.id)
            .where(
                UserQuestionAttempt.user_id == user_id,
                UserQuestionAttempt.created_at >= twelve_weeks_ago,
            )
            .order_by(UserQuestionAttempt.created_at)
        )
        rows = result.all()

        weekly_data = defaultdict(lambda: {"correct": 0, "total": 0, "systems": defaultdict(lambda: {"correct": 0, "total": 0})})

        for system_val, is_correct, created_at in rows:
            system = system_val.value if hasattr(system_val, "value") else str(system_val)
            week_key = created_at.strftime("%Y-W%V")
            weekly_data[week_key]["total"] += 1
            weekly_data[week_key]["systems"][system]["total"] += 1
            if is_correct:
                weekly_data[week_key]["correct"] += 1
                weekly_data[week_key]["systems"][system]["correct"] += 1

        sorted_weeks = sorted(weekly_data.keys())

        current_week = None
        previous_week = None
        if len(sorted_weeks) >= 2:
            current_week = sorted_weeks[-1]
            previous_week = sorted_weeks[-2]

        system_breakdown = []
        if current_week:
            current_systems = weekly_data[current_week]["systems"]
            previous_systems = weekly_data[previous_week]["systems"] if previous_week else {}

            all_systems = set(list(current_systems.keys()) + list(previous_systems.keys()))
            for system in sorted(all_systems):
                c = current_systems[system]
                p = previous_systems.get(system, {"correct": 0, "total": 0})
                cur_acc = c["correct"] / c["total"] if c["total"] > 0 else 0
                prev_acc = p["correct"] / p["total"] if p["total"] > 0 else 0

                system_breakdown.append({
                    "system": system,
                    "current_accuracy": round(cur_acc * 100, 1),
                    "previous_accuracy": round(prev_acc * 100, 1),
                    "change": round((cur_acc - prev_acc) * 100, 1),
                })

        weekly_trends = []
        for i, week in enumerate(sorted_weeks):
            wd = weekly_data[week]
            accuracy = wd["correct"] / wd["total"] if wd["total"] > 0 else 0
            predicted_score = None
            if target_exam := (await self.db.get(User, user_id)).target_exam:
                if target_exam == "step_2_ck":
                    predicted_score = 150 + (accuracy * 100) + (wd["total"] / 50)
                    predicted_score = round(min(280, predicted_score))

            weekly_trends.append({
                "week": week,
                "accuracy": round(accuracy * 100, 1),
                "predicted_score": predicted_score,
                "questions_done": wd["total"],
            })

        overall_row = await self.db.execute(
            select(
                func.count(UserQuestionAttempt.id),
                func.sum(cast(UserQuestionAttempt.is_correct, Integer)),
            ).where(UserQuestionAttempt.user_id == user_id)
        )
        overall = overall_row.one()
        overall_total = overall[0] or 0
        overall_correct = overall[1] or 0
        overall_accuracy = round((overall_correct / overall_total * 100), 1) if overall_total > 0 else 0

        return {
            "weekly_trends": weekly_trends,
            "system_breakdown": system_breakdown,
            "overall_accuracy": overall_accuracy,
            "total_questions_done": overall_total,
        }

    async def _compute_user_stats(self, user_id: uuid.UUID) -> dict:
        result = await self.db.execute(
            select(
                func.count(UserQuestionAttempt.id),
                func.sum(cast(UserQuestionAttempt.is_correct, Integer)),
            ).where(UserQuestionAttempt.user_id == user_id)
        )
        row = result.one()
        total = row[0] or 0
        correct = row[1] or 0

        return {
            "total_attempts": total,
            "correct_answers": correct,
            "accuracy": correct / total if total > 0 else 0,
        }

    async def _compute_peer_stats(self, exam: str) -> dict:
        result = await self.db.execute(
            select(
                UserQuestionAttempt.user_id,
                func.count(UserQuestionAttempt.id),
                func.sum(cast(UserQuestionAttempt.is_correct, Integer)),
            )
            .join(Question, UserQuestionAttempt.question_id == Question.id)
            .where(Question.exam == exam)
            .group_by(UserQuestionAttempt.user_id)
        )
        rows = result.all()

        accuracies = []
        question_counts = []

        for uid, total, correct in rows:
            total = total or 0
            correct = correct or 0
            if total > 0:
                accuracies.append(correct / total)
                question_counts.append(total)

        return {
            "accuracies": accuracies,
            "question_counts": question_counts,
            "avg_accuracy": sum(accuracies) / len(accuracies) if accuracies else 0,
            "max_accuracy": max(accuracies) if accuracies else 0,
            "avg_questions": sum(question_counts) / len(question_counts) if question_counts else 0,
            "max_questions": max(question_counts) if question_counts else 0,
        }

    @staticmethod
    def _calculate_percentile(value: float, distribution: list[float]) -> int:
        if not distribution:
            return 50
        count_below = sum(1 for v in distribution if v <= value)
        return int((count_below / len(distribution)) * 100)

    @staticmethod
    def _sigmoid(x: float) -> float:
        return 1 / (1 + math.exp(-x))
