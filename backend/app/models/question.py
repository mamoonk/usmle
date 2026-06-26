import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Text, Boolean, Integer, Float, DateTime, ForeignKey, Enum as SAEnum, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base
import enum


class QuestionDifficulty(str, enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuestionSystem(str, enum.Enum):
    CARDIOLOGY = "cardiology"
    PULMONOLOGY = "pulmonology"
    GASTROENTEROLOGY = "gastroenterology"
    NEPHROLOGY = "nephrology"
    ENDOCRINOLOGY = "endocrinology"
    NEUROLOGY = "neurology"
    PSYCHIATRY = "psychiatry"
    MUSCULOSKELETAL = "musculoskeletal"
    REPRODUCTIVE = "reproductive"
    HEMATOLOGY_ONCOLOGY = "hematology_oncology"
    INFECTIOUS_DISEASE = "infectious_disease"
    DERMATOLOGY = "dermatology"
    IMMUNOLOGY_ALLERGY = "immunology_allergy"
    MULTISYSTEM = "multisystem"


class QuestionDiscipline(str, enum.Enum):
    PATHOLOGY = "pathology"
    PHARMACOLOGY = "pharmacology"
    MICROBIOLOGY = "microbiology"
    IMMUNOLOGY = "immunology"
    BEHAVIORAL_SCIENCE = "behavioral_science"
    BIOCHEMISTRY = "biochemistry"
    PHYSIOLOGY = "physiology"
    ANATOMY = "anatomy"
    BIOSTATISTICS_EPIDEMIOLOGY = "biostatistics_epidemiology"
    ETHICS = "ethics"


class QuestionExam(str, enum.Enum):
    STEP_1 = "step_1"
    STEP_2_CK = "step_2_ck"
    STEP_3 = "step_3"


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    stem: Mapped[str] = mapped_column(Text, nullable=False)
    system: Mapped[QuestionSystem] = mapped_column(
        SAEnum(QuestionSystem, name="question_system"), nullable=False
    )
    discipline: Mapped[QuestionDiscipline] = mapped_column(
        SAEnum(QuestionDiscipline, name="question_discipline"), nullable=False
    )
    exam: Mapped[QuestionExam] = mapped_column(
        SAEnum(QuestionExam, name="question_exam"), nullable=False
    )
    difficulty: Mapped[QuestionDifficulty] = mapped_column(
        SAEnum(QuestionDifficulty, name="question_difficulty"), nullable=False
    )
    correct_option_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    is_retired: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    tags: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    options: Mapped[list["QuestionOption"]] = relationship(
        back_populates="question", cascade="all, delete-orphan"
    )
    explanation: Mapped["QuestionExplanation | None"] = relationship(
        back_populates="question", uselist=False, cascade="all, delete-orphan"
    )
    attempts: Mapped[list["UserQuestionAttempt"]] = relationship(
        back_populates="question", cascade="all, delete-orphan"
    )


class QuestionOption(Base):
    __tablename__ = "question_options"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False
    )
    label: Mapped[str] = mapped_column(String(10), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    question: Mapped["Question"] = relationship(back_populates="options")


class QuestionExplanation(Base):
    __tablename__ = "question_explanations"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("questions.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    correct_rationale: Mapped[str] = mapped_column(Text, nullable=False)
    distractors_rationale: Mapped[dict] = mapped_column(JSONB, nullable=False)
    educational_objective: Mapped[str] = mapped_column(Text, nullable=False)
    major_takeaway: Mapped[str] = mapped_column(Text, nullable=False)
    references: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    question: Mapped["Question"] = relationship(back_populates="explanation")


class UserQuestionAttempt(Base):
    __tablename__ = "user_question_attempts"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False
    )
    selected_option_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    time_spent_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_marked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    mode: Mapped[str] = mapped_column(String(20), default="tutor")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    question: Mapped["Question"] = relationship(back_populates="attempts")
