from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.services.predictor_service import PredictorService
from app.models.user import User
from app.models.predictor import ScoreValidation
from app.api.deps import get_current_active_user

router = APIRouter(prefix="/predictor", tags=["predictor"])


class ScoreValidationRequest(BaseModel):
    exam: str
    score: int
    date_taken: str


@router.get("/readiness")
async def get_readiness(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = PredictorService(db)
    try:
        result = await service.get_prediction(user.id)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(e)
        )


@router.post("/validate")
async def validate_score(
    data: ScoreValidationRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    try:
        date_taken = datetime.strptime(data.date_taken, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid date format. Use YYYY-MM-DD.",
        )

    validation = ScoreValidation(
        user_id=user.id,
        exam=data.exam,
        score=data.score,
        date_taken=date_taken,
    )
    db.add(validation)

    return {"detail": "Score recorded for validation"}


@router.get("/validation/analytics")
async def get_validation_analytics(
    exam: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    """Get predictor validation analytics (admin only)."""
    from app.models.user import UserRole
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = PredictorService(db)
    result = await service.get_validation_analytics(exam)
    return result
