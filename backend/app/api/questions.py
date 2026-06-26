import uuid

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.question import (
    QuestionResponse, QuestionWithExplanationResponse,
    QuestionOptionResponse, QuestionExplanationResponse,
    AnswerSubmission, AnswerResult, QuestionListParams,
)
from app.services.question_service import QuestionService
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/questions", tags=["questions"])


@router.get("", response_model=dict)
async def list_questions(
    exam: str | None = Query(None),
    system: str | None = Query(None),
    discipline: str | None = Query(None),
    difficulty: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = QuestionService(db)
    questions, total = await service.get_questions(
        exam=exam, system=system, discipline=discipline,
        difficulty=difficulty, limit=limit, offset=offset,
    )

    items = []
    for q in questions:
        items.append(QuestionResponse(
            id=q.id,
            stem=q.stem,
            system=q.system.value,
            discipline=q.discipline.value,
            exam=q.exam.value,
            difficulty=q.difficulty.value,
            options=[QuestionOptionResponse(
                id=o.id, label=o.label, text=o.text, order=o.order
            ) for o in q.options],
            tags=q.tags,
        ))

    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{question_id}", response_model=QuestionWithExplanationResponse)
async def get_question(
    question_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = QuestionService(db)
    question = await service.get_question_by_id(question_id)
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    return QuestionWithExplanationResponse(
        id=question.id,
        stem=question.stem,
        system=question.system.value,
        discipline=question.discipline.value,
        exam=question.exam.value,
        difficulty=question.difficulty.value,
        options=[QuestionOptionResponse(
            id=o.id, label=o.label, text=o.text, order=o.order
        ) for o in question.options],
        tags=question.tags,
        explanation=QuestionExplanationResponse(
            correct_rationale=question.explanation.correct_rationale,
            distractors_rationale=question.explanation.distractors_rationale,
            educational_objective=question.explanation.educational_objective,
            major_takeaway=question.explanation.major_takeaway,
            references=question.explanation.references,
        ) if question.explanation else None,
    )


@router.post("/submit", response_model=AnswerResult)
async def submit_answer(
    data: AnswerSubmission,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = QuestionService(db)
    try:
        is_correct, correct_option_id, explanation = await service.submit_answer(
            user_id=user.id,
            question_id=data.question_id,
            selected_option_id=data.selected_option_id,
            time_spent_seconds=data.time_spent_seconds,
            mode=data.mode,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return AnswerResult(
        question_id=data.question_id,
        is_correct=is_correct,
        correct_option_id=correct_option_id,
        explanation=QuestionExplanationResponse(
            correct_rationale=explanation.correct_rationale,
            distractors_rationale=explanation.distractors_rationale,
            educational_objective=explanation.educational_objective,
            major_takeaway=explanation.major_takeaway,
            references=explanation.references,
        ) if explanation else None,
    )


@router.get("/stats/summary", response_model=dict)
async def get_stats(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = QuestionService(db)
    stats = await service.get_stats(user.id)
    return stats
