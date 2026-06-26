from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.beta import BetaApplication, BetaStatus

router = APIRouter(prefix="/beta", tags=["beta"])


class BetaApplyRequest(BaseModel):
    name: str
    email: EmailStr
    school: str
    year: str
    target_exam: str
    test_date: date


class BetaStatusResponse(BaseModel):
    status: str
    name: str
    email: str
    created_at: str


@router.post("/apply", status_code=status.HTTP_201_CREATED)
async def apply_to_beta(data: BetaApplyRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(
        select(BetaApplication).where(BetaApplication.email == data.email)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An application with this email already exists.",
        )

    application = BetaApplication(
        name=data.name,
        email=data.email,
        school=data.school,
        year=data.year,
        target_exam=data.target_exam,
        test_date=data.test_date,
    )
    db.add(application)

    return {"detail": "Beta application submitted successfully", "email": data.email}


@router.get("/status/{email}", response_model=BetaStatusResponse)
async def get_beta_status(email: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(BetaApplication).where(BetaApplication.email == email)
    )
    application = result.scalar_one_or_none()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No application found for this email.",
        )

    return BetaStatusResponse(
        status=application.status.value,
        name=application.name,
        email=application.email,
        created_at=application.created_at.isoformat(),
    )
