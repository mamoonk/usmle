import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.question import (
    Question, QuestionOption, QuestionExplanation, UserQuestionAttempt,
    QuestionExam, QuestionSystem, QuestionDifficulty, QuestionDiscipline,
)


class QuestionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_questions(
        self,
        exam: str | None = None,
        system: str | None = None,
        discipline: str | None = None,
        difficulty: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Question], int]:
        query = select(Question).options(
            joinedload(Question.options),
        ).where(Question.is_retired == False)

        if exam:
            query = query.where(Question.exam == exam)
        if system:
            query = query.where(Question.system == system)
        if discipline:
            query = query.where(Question.discipline == discipline)
        if difficulty:
            query = query.where(Question.difficulty == difficulty)

        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query)

        query = query.order_by(Question.created_at.desc()).offset(offset).limit(limit)
        result = await self.db.execute(query)
        questions = list(result.unique().scalars().all())

        return questions, total or 0

    async def get_question_by_id(self, question_id: uuid.UUID) -> Question | None:
        query = (
            select(Question)
            .options(joinedload(Question.options), joinedload(Question.explanation))
            .where(Question.id == question_id, Question.is_retired == False)
        )
        result = await self.db.execute(query)
        return result.unique().scalar_one_or_none()

    async def submit_answer(
        self,
        user_id: uuid.UUID,
        question_id: uuid.UUID,
        selected_option_id: uuid.UUID,
        time_spent_seconds: int | None = None,
        mode: str = "tutor",
    ) -> tuple[bool, uuid.UUID, QuestionExplanation | None]:
        question = await self.get_question_by_id(question_id)
        if not question:
            raise ValueError("Question not found")

        is_correct = question.correct_option_id == selected_option_id

        attempt = UserQuestionAttempt(
            user_id=user_id,
            question_id=question_id,
            selected_option_id=selected_option_id,
            is_correct=is_correct,
            time_spent_seconds=time_spent_seconds,
            mode=mode,
        )
        self.db.add(attempt)

        return is_correct, question.correct_option_id, question.explanation

    async def get_stats(self, user_id: uuid.UUID) -> dict:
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

        return {
            "total_attempts": total,
            "correct_answers": correct,
            "accuracy": round(correct / total * 100, 1) if total > 0 else 0.0,
        }
