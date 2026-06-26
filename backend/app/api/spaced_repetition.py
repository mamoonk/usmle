import uuid

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.spaced_repetition import (
    ReviewCardResponse, ReviewCardCreate, ReviewSubmit, ReviewResult,
    CardStats, AnkiExport, AnkiImport,
)
from app.services.fsrs_service import FsrsService
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/cards", tags=["spaced-repetition"])


@router.get("/due", response_model=list[ReviewCardResponse])
async def get_due_cards(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = FsrsService(db)
    cards = await service.get_due_cards(user.id, limit)
    return cards


@router.post("", response_model=ReviewCardResponse, status_code=status.HTTP_201_CREATED)
async def create_card(
    data: ReviewCardCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = FsrsService(db)
    card = await service.schedule_card(
        user_id=user.id,
        front=data.front_content,
        back=data.back_content,
        question_id=data.question_id,
        source_type=data.source_type,
    )
    return card


@router.post("/{card_id}/review", response_model=ReviewResult)
async def review_card(
    card_id: uuid.UUID,
    data: ReviewSubmit,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    if data.rating not in (1, 2, 3, 4):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Rating must be 1 (again), 2 (hard), 3 (good), or 4 (easy)",
        )

    service = FsrsService(db)
    try:
        card = await service.review_card(
            card_id=card_id,
            rating=data.rating,
            review_duration_ms=data.review_duration_ms,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return ReviewResult(
        card_id=card.id,
        rating=data.rating,
        difficulty=card.difficulty,
        stability=card.stability,
        scheduled_days=card.scheduled_days,
        next_review=card.next_review,
    )


@router.get("/stats", response_model=CardStats)
async def get_card_stats(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = FsrsService(db)
    stats = await service.get_card_stats(user.id)
    return CardStats(**stats)


@router.post("/export/anki", response_model=AnkiExport)
async def export_anki(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = FsrsService(db)
    data = await service.export_to_anki(user.id)
    return AnkiExport(**data)


@router.post("/import/anki", response_model=list[ReviewCardResponse])
async def import_anki(
    data: AnkiImport,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = FsrsService(db)
    cards = await service.import_from_anki(user.id, data.model_dump())
    return cards
