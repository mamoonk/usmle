import uuid
from datetime import datetime, timezone

import stripe
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.subscription import Subscription, SubscriptionFeature, SubscriptionTier
from app.schemas.subscription import PricingPlan, CreateSubscriptionRequest


FEATURE_MAP: dict[SubscriptionTier, list[str]] = {
    SubscriptionTier.FREE: ["qbank_basic"],
    SubscriptionTier.STEP_1: ["qbank", "mocks", "ai_tutor"],
    SubscriptionTier.STEP_2_CK: ["qbank", "mocks", "ai_tutor", "analytics"],
    SubscriptionTier.ULTIMATE: ["qbank", "mocks", "ai_tutor", "analytics", "anki_export", "ccs"],
    SubscriptionTier.INSTITUTIONAL: ["qbank", "mocks", "ai_tutor", "analytics", "anki_export", "ccs", "admin"],
}


PLANS: list[PricingPlan] = [
    PricingPlan(
        tier="free", label="Free",
        price_monthly=0, price_yearly=0,
        description="Basic Q-bank access to get started",
        features=["Limited Q-Bank (20 questions/day)", "Basic performance stats"],
        highlighted=False,
    ),
    PricingPlan(
        tier="step_1", label="Step 1 Pass",
        price_monthly=4999, price_yearly=49900,
        description="Full Step 1 preparation suite",
        features=["Unlimited Q-Bank (Step 1)", "Mock exams with NBME-style scoring",
                   "AI Tutor for Step 1 topics"],
        highlighted=True,
    ),
    PricingPlan(
        tier="step_2_ck", label="Step 2 CK Pass",
        price_monthly=5999, price_yearly=59900,
        description="Full Step 2 CK preparation suite",
        features=["Unlimited Q-Bank (Step 2 CK)", "Mock exams with NBME-style scoring",
                   "AI Tutor", "Advanced analytics & weakness detection"],
        highlighted=False,
    ),
    PricingPlan(
        tier="ultimate", label="Ultimate",
        price_monthly=7999, price_yearly=79900,
        description="Everything across all exams",
        features=["Unlimited Q-Bank (all exams)", "All mock exams", "AI Tutor",
                   "Advanced analytics", "Anki export", "CCS practice cases",
                   "High-yield courseware library"],
        highlighted=True,
    ),
    PricingPlan(
        tier="institutional", label="Institutional",
        price_monthly=0, price_yearly=0,
        description="For schools and programs",
        features=["Everything in Ultimate", "Bulk account management",
                   "Custom exam creation", "Admin dashboard", "Priority support"],
        highlighted=False,
    ),
]

STRIPE_PRICE_IDS: dict[SubscriptionTier, dict[str, str]] = {
    SubscriptionTier.STEP_1: {
        "monthly": "price_step1_monthly",
        "yearly": "price_step1_yearly",
    },
    SubscriptionTier.STEP_2_CK: {
        "monthly": "price_step2ck_monthly",
        "yearly": "price_step2ck_yearly",
    },
    SubscriptionTier.ULTIMATE: {
        "monthly": "price_ultimate_monthly",
        "yearly": "price_ultimate_yearly",
    },
}


if settings.STRIPE_SECRET_KEY:
    stripe.api_key = settings.STRIPE_SECRET_KEY


class SubscriptionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_or_create_subscription(self, user_id: uuid.UUID) -> Subscription:
        q = select(Subscription).where(Subscription.user_id == user_id)
        result = await self.db.execute(q)
        sub = result.scalar_one_or_none()
        if not sub:
            sub = Subscription(
                user_id=user_id,
                tier=SubscriptionTier.FREE,
                is_active=True,
            )
            self.db.add(sub)
            await self.db.flush()
        return sub

    async def get_user_tier(self, user_id: uuid.UUID) -> SubscriptionTier:
        sub = await self.get_or_create_subscription(user_id)
        return sub.tier

    async def check_feature_access(self, user_id: uuid.UUID, feature_key: str) -> bool:
        tier = await self.get_user_tier(user_id)
        features = FEATURE_MAP.get(tier, [])
        return feature_key in features

    async def create_checkout_session(
        self, user_id: uuid.UUID, tier: SubscriptionTier, billing: str = "monthly",
        user_email: str = "", success_url: str = "", cancel_url: str = "",
    ) -> str:
        if not settings.STRIPE_SECRET_KEY:
            sub = await self.get_or_create_subscription(user_id)
            sub.tier = tier
            sub.is_active = True
            sub.stripe_customer_id = f"cus_mock_{uuid.uuid4().hex[:12]}"
            sub.stripe_subscription_id = f"sub_mock_{uuid.uuid4().hex[:12]}"
            sub.current_period_start = datetime.now(timezone.utc)
            sub.canceled_at = None
            if tier == SubscriptionTier.FREE:
                sub.current_period_end = None
            elif tier == SubscriptionTier.INSTITUTIONAL:
                sub.current_period_end = datetime.now(timezone.utc).replace(year=datetime.now(timezone.utc).year + 1)
            else:
                sub.current_period_end = datetime.now(timezone.utc).replace(month=datetime.now(timezone.utc).month + 1)
            await self.db.flush()
            return "/subscription/my"

        price_id = STRIPE_PRICE_IDS.get(tier, {}).get(billing)
        if not price_id:
            raise ValueError(f"No price configured for tier={tier}, billing={billing}")

        sub = await self.get_or_create_subscription(user_id)
        customer_id = sub.stripe_customer_id

        if not customer_id:
            customer = stripe.Customer.create(
                email=user_email,
                metadata={"user_id": str(user_id)},
            )
            customer_id = customer.id
            sub.stripe_customer_id = customer_id
            await self.db.flush()

        session = stripe.checkout.Session.create(
            customer=customer_id,
            mode="subscription",
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=success_url or "http://localhost:3000/subscription?success=true",
            cancel_url=cancel_url or "http://localhost:3000/subscription?canceled=true",
            metadata={"user_id": str(user_id), "tier": tier.value},
        )

        return session.url

    async def create_subscription(self, user_id: uuid.UUID, data: CreateSubscriptionRequest) -> Subscription:
        sub = await self.get_or_create_subscription(user_id)
        sub.tier = data.tier
        sub.is_active = True
        if settings.STRIPE_SECRET_KEY:
            if sub.stripe_customer_id:
                stripe.Customer.modify(
                    sub.stripe_customer_id,
                    metadata={"user_id": str(user_id)},
                )
        else:
            sub.stripe_customer_id = f"cus_mock_{uuid.uuid4().hex[:12]}"
            sub.stripe_subscription_id = f"sub_mock_{uuid.uuid4().hex[:12]}"
        sub.current_period_start = datetime.now(timezone.utc)
        sub.canceled_at = None
        if data.tier == SubscriptionTier.FREE:
            sub.current_period_end = None
        elif data.tier == SubscriptionTier.INSTITUTIONAL:
            sub.current_period_end = datetime.now(timezone.utc).replace(year=datetime.now(timezone.utc).year + 1)
        else:
            sub.current_period_end = datetime.now(timezone.utc).replace(month=datetime.now(timezone.utc).month + 1)
        await self.db.flush()
        return sub

    async def cancel_subscription(self, user_id: uuid.UUID) -> Subscription:
        sub = await self.get_or_create_subscription(user_id)
        if settings.STRIPE_SECRET_KEY and sub.stripe_subscription_id:
            try:
                stripe.Subscription.modify(
                    sub.stripe_subscription_id,
                    cancel_at_period_end=True,
                )
            except stripe.StripeError:
                pass
        sub.tier = SubscriptionTier.FREE
        sub.is_active = False
        sub.canceled_at = datetime.now(timezone.utc)
        await self.db.flush()
        return sub

    def get_pricing_plans(self) -> list[PricingPlan]:
        return PLANS

    async def handle_webhook(self, payload: bytes, signature: str) -> bool:
        if settings.STRIPE_WEBHOOK_SECRET:
            try:
                event = stripe.Webhook.construct_event(
                    payload, signature, settings.STRIPE_WEBHOOK_SECRET
                )
            except stripe.error.SignatureVerificationError:
                raise ValueError("Invalid webhook signature")
        else:
            return True

        event_type = event.get("type")
        data = event.get("data", {}).get("object", {})

        if event_type == "checkout.session.completed":
            metadata = data.get("metadata", {})
            user_id_str = metadata.get("user_id")
            tier_str = metadata.get("tier")
            if user_id_str and tier_str:
                user_id = uuid.UUID(user_id_str)
                tier = SubscriptionTier(tier_str)
                sub = await self.get_or_create_subscription(user_id)
                sub.tier = tier
                sub.is_active = True
                sub.stripe_subscription_id = data.get("subscription")
                sub.current_period_start = datetime.fromtimestamp(
                    data.get("created", 0), tz=timezone.utc
                )
                sub.canceled_at = None
                await self.db.flush()

        elif event_type in ("customer.subscription.updated", "customer.subscription.deleted"):
            stripe_sub_id = data.get("id")
            status = data.get("status")
            if stripe_sub_id and status == "canceled":
                q = select(Subscription).where(
                    Subscription.stripe_subscription_id == stripe_sub_id
                )
                result = await self.db.execute(q)
                sub = result.scalar_one_or_none()
                if sub:
                    sub.tier = SubscriptionTier.FREE
                    sub.is_active = False
                    sub.canceled_at = datetime.now(timezone.utc)
                    await self.db.flush()

        elif event_type == "invoice.payment_succeeded":
            stripe_sub_id = data.get("subscription")
            period_end = data.get("period_end")
            if stripe_sub_id and period_end:
                q = select(Subscription).where(
                    Subscription.stripe_subscription_id == stripe_sub_id
                )
                result = await self.db.execute(q)
                sub = result.scalar_one_or_none()
                if sub:
                    sub.is_active = True
                    sub.current_period_end = datetime.fromtimestamp(
                        period_end, tz=timezone.utc
                    )
                    await self.db.flush()

        elif event_type == "invoice.payment_failed":
            stripe_sub_id = data.get("subscription")
            if stripe_sub_id:
                q = select(Subscription).where(
                    Subscription.stripe_subscription_id == stripe_sub_id
                )
                result = await self.db.execute(q)
                sub = result.scalar_one_or_none()
                if sub:
                    sub.is_active = False
                    await self.db.flush()

        return True
