import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.subscription import SubscriptionTier


class SubscriptionResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    tier: str
    stripe_customer_id: str | None = None
    stripe_subscription_id: str | None = None
    is_active: bool
    current_period_start: datetime | None = None
    current_period_end: datetime | None = None
    canceled_at: datetime | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class PricingPlan(BaseModel):
    tier: str
    label: str
    price_monthly: int
    price_yearly: int
    description: str
    features: list[str]
    highlighted: bool = False


class CreateSubscriptionRequest(BaseModel):
    tier: SubscriptionTier
    payment_method_id: str | None = None


class SubscriptionWebhookPayload(BaseModel):
    stripe_event_type: str
    stripe_data: dict
    signature: str | None = None
