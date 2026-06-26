import uuid
import enum
from datetime import datetime, timezone

from sqlalchemy import String, Text, Boolean, Integer, Float, DateTime, ForeignKey, Enum as SAEnum, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class CcsStatus(str, enum.Enum):
    STABLE = "stable"
    WORSENING = "worsening"
    CRITICAL = "critical"
    RESOLVED = "resolved"


class CcsCase(Base):
    __tablename__ = "ccs_cases"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    presenting_complaint: Mapped[str] = mapped_column(String(500), nullable=False)
    history: Mapped[str] = mapped_column(Text, nullable=False)
    vital_signs: Mapped[dict] = mapped_column(JSONB, nullable=False)
    physical_exam: Mapped[str] = mapped_column(Text, nullable=False)
    expected_diagnosis: Mapped[str] = mapped_column(String(500), nullable=False)
    expected_actions: Mapped[list] = mapped_column(JSONB, nullable=False)
    case_duration_minutes: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
    status_updates: Mapped[list] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    actions: Mapped[list["CcsAction"]] = relationship(
        back_populates="case", cascade="all, delete-orphan"
    )


class CcsAction(Base):
    __tablename__ = "ccs_actions"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    case_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("ccs_cases.id", ondelete="CASCADE"), nullable=False
    )
    action_type: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    case: Mapped["CcsCase"] = relationship(back_populates="actions")


class CcsSession(Base):
    __tablename__ = "ccs_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    case_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("ccs_cases.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[CcsStatus] = mapped_column(
        SAEnum(CcsStatus, name="ccs_status"), default=CcsStatus.STABLE, nullable=False
    )
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # Simulated case time in minutes (student-controlled, not real elapsed time)
    simulated_time_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False, server_default="0")
    # Current vitals snapshot — updated as time advances
    current_vitals: Mapped[dict] = mapped_column(JSONB, nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    actions: Mapped[list["CcsSessionAction"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )

    case: Mapped["CcsCase"] = relationship(backref="sessions")


class CcsSessionAction(Base):
    __tablename__ = "ccs_session_actions"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("ccs_sessions.id", ondelete="CASCADE"), nullable=False
    )
    action_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("ccs_actions.id", ondelete="SET NULL"), nullable=True
    )
    action_type: Mapped[str] = mapped_column(String(50), nullable=False)
    action_text: Mapped[str] = mapped_column(Text, nullable=False)
    time_elapsed_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Simulated minutes into the case when this order's result becomes available
    result_available_at_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # The simulated result text returned when time is advanced past result_available_at_minutes
    result_text: Mapped[str | None] = mapped_column(Text, nullable=True)

    session: Mapped["CcsSession"] = relationship(back_populates="actions")
