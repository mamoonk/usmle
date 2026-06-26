from fastapi import APIRouter, Depends, HTTPException, status, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.subscription import (
    SubscriptionResponse,
    PricingPlan,
    CreateSubscriptionRequest,
)
from app.models.subscription import SubscriptionTier
from app.services.subscription_service import SubscriptionService
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/subscription", tags=["subscription"])


class CheckoutRequest(BaseModel):
    tier: SubscriptionTier
    billing: str = "monthly"
    success_url: str = ""
    cancel_url: str = ""


@router.get("/plans", response_model=list[PricingPlan])
async def get_plans():
    service = SubscriptionService.__new__(SubscriptionService)
    return service.get_pricing_plans()


@router.get("/my", response_model=SubscriptionResponse)
async def get_my_subscription(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = SubscriptionService(db)
    sub = await service.get_or_create_subscription(user.id)
    return sub


@router.post("/create-checkout-session", response_model=dict)
async def create_checkout_session(
    data: CheckoutRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = SubscriptionService(db)
    try:
        url = await service.create_checkout_session(
            user_id=user.id,
            tier=data.tier,
            billing=data.billing,
            user_email=user.email or "",
            success_url=data.success_url,
            cancel_url=data.cancel_url,
        )
        return {"url": url}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/create", response_model=SubscriptionResponse)
async def create_subscription(
    data: CreateSubscriptionRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = SubscriptionService(db)
    try:
        sub = await service.create_subscription(user.id, data)
        return sub
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/cancel", response_model=SubscriptionResponse)
async def cancel_subscription(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = SubscriptionService(db)
    sub = await service.cancel_subscription(user.id)
    return sub


@router.post("/webhook", response_model=dict)
async def stripe_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    payload = await request.body()
    signature = request.headers.get("stripe-signature", "")
    service = SubscriptionService(db)
    try:
        await service.handle_webhook(payload, signature)
        return {"status": "ok"}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/features/{feature_key}", response_model=dict)
async def check_feature(
    feature_key: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = SubscriptionService(db)
    has_access = await service.check_feature_access(user.id, feature_key)
    return {"feature": feature_key, "has_access": has_access}


@router.get("/tier", response_model=dict)
async def get_tier(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = SubscriptionService(db)
    tier = await service.get_user_tier(user.id)
    return {"tier": tier.value}
