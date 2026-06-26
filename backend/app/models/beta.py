import uuid
from datetime import date, datetime, timezone

from sqlalchemy import String, Date, DateTime, Enum as SAEnum, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
import enum


class BetaStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    JOINED = "joined"


class BetaApplication(Base):
    __tablename__ = "beta_applications"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    school: Mapped[str] = mapped_column(String(255), nullable=False)
    year: Mapped[str] = mapped_column(String(50), nullable=False)
    target_exam: Mapped[str] = mapped_column(String(50), nullable=False)
    test_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[BetaStatus] = mapped_column(
        SAEnum(BetaStatus, name="beta_status"), default=BetaStatus.PENDING, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
