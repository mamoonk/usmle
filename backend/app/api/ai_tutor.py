import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.services.ai_tutor_service import AiTutorService
from app.schemas.ai_tutor import (
    ExplainRequest,
    ExplainResponse,
    QueryRequest,
    QueryResponse,
    SummarizeRequest,
    SummarizeResponse,
    FlagRequest,
    FlagResponse,
    EvalMetricsResponse,
    InteractionHistoryResponse,
    InteractionHistoryItem,
    ReviewRequest,
    ReviewResponse,
    FlaggedQueueResponse,
    FlaggedQueueItem,
)

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/explain/{question_id}", response_model=ExplainResponse)
async def explain_question(
    question_id: str,
    body: ExplainRequest | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = AiTutorService(db)
    try:
        result = await service.explain_question(
            uuid.UUID(question_id), user.id, body.user_answer if body else None
        )
        return ExplainResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/query", response_model=QueryResponse)
async def answer_query(
    body: QueryRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = AiTutorService(db)
    context_ids = None
    if body.context_question_ids:
        context_ids = [uuid.UUID(qid) for qid in body.context_question_ids]

    result = await service.answer_query(user.id, body.query, context_ids)
    return QueryResponse(**result)


@router.post("/summarize", response_model=SummarizeResponse)
async def generate_summary(
    body: SummarizeRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = AiTutorService(db)
    result = await service.generate_summary(user.id, body.topic, body.system)
    return SummarizeResponse(**result)


@router.post("/flag", response_model=FlagResponse)
async def flag_response(
    body: FlagRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = AiTutorService(db)
    try:
        result = await service.flag_response(body.response_id, user.id, body.issue_type)
        return FlagResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/eval/metrics", response_model=EvalMetricsResponse)
async def get_eval_metrics(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = AiTutorService(db)
    result = await service.get_eval_metrics()
    return EvalMetricsResponse(**result)


@router.get("/history", response_model=InteractionHistoryResponse)
async def get_interaction_history(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = AiTutorService(db)
    interactions = await service.get_interaction_history(user.id, limit)
    return InteractionHistoryResponse(
        interactions=[InteractionHistoryItem(**i) for i in interactions]
    )


@router.get("/flagged-queue", response_model=FlaggedQueueResponse)
async def get_flagged_queue(
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    """Get flagged AI interactions awaiting expert review (admin only)."""
    from app.models.user import UserRole
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = AiTutorService(db)
    queue = await service.get_flagged_queue(limit)
    return FlaggedQueueResponse(
        flagged_items=[FlaggedQueueItem(**item) for item in queue]
    )


@router.post("/review", response_model=ReviewResponse)
async def review_interaction(
    body: ReviewRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    """Expert review of a flagged AI interaction (admin only)."""
    from app.models.user import UserRole
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = AiTutorService(db)
    try:
        result = await service.review_interaction(
            body.interaction_id, user.id, body.status, body.notes
        )
        return ReviewResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
