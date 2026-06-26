import uuid
from datetime import datetime

from pydantic import BaseModel


class ReviewCardResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    question_id: uuid.UUID | None = None
    source_type: str
    front_content: str
    back_content: str
    difficulty: float
    stability: float
    elapsed_days: int
    scheduled_days: int
    reps: int
    review_count: int
    last_review: datetime | None = None
    next_review: datetime | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReviewCardCreate(BaseModel):
    question_id: uuid.UUID | None = None
    source_type: str = "question"
    front_content: str
    back_content: str


class ReviewSubmit(BaseModel):
    rating: int  # 1=again, 2=hard, 3=good, 4=easy
    review_duration_ms: int | None = None


class ReviewResult(BaseModel):
    card_id: uuid.UUID
    rating: int
    difficulty: float
    stability: float
    scheduled_days: int
    next_review: datetime


class CardStats(BaseModel):
    total_cards: int
    cards_due_today: int
    cards_reviewed_today: int
    average_retention: float
    streak: int


class AnkiExport(BaseModel):
    cards: list[dict]
    format_note: str = "Anki-compatible JSON. Import via Anki's JSON import add-on."


class AnkiImport(BaseModel):
    cards: list[dict]
