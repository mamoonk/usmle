from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.services.weakness_service import WeaknessService
from app.schemas.weakness import WeaknessAnalysis, WeaknessHeatmap, GenerateCardsResult

router = APIRouter(prefix="/weakness", tags=["weakness"])


@router.get("/analysis", response_model=WeaknessAnalysis)
async def get_weakness_analysis(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = WeaknessService(db)
    result = await service.analyze_weaknesses(user.id)
    return WeaknessAnalysis(**result)


@router.post("/generate-cards", response_model=GenerateCardsResult)
async def generate_cards(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = WeaknessService(db)
    cards = await service.generate_review_cards(user.id, limit)

    return GenerateCardsResult(
        cards_created=len(cards),
        cards=[
            {
                "id": str(c.id),
                "front_content": c.front_content,
                "back_content": c.back_content,
                "source_type": c.source_type,
            }
            for c in cards
        ],
    )


@router.get("/heatmap", response_model=WeaknessHeatmap)
async def get_weakness_heatmap(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = WeaknessService(db)
    result = await service.get_weakness_heatmap(user.id)
    return WeaknessHeatmap(**result)
