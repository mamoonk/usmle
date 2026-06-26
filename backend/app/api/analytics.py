from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.services.analytics_service import AnalyticsService
from app.schemas.analytics import (
    PeerComparisonResponse,
    PerformanceTrendsResponse,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/peer-comparison", response_model=PeerComparisonResponse)
async def get_peer_comparison(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = AnalyticsService(db)
    result = await service.get_peer_comparison(user.id)
    return PeerComparisonResponse(**result)


@router.get("/trends", response_model=PerformanceTrendsResponse)
async def get_performance_trends(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = AnalyticsService(db)
    result = await service.get_performance_trends(user.id)
    return PerformanceTrendsResponse(**result)
