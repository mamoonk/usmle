import uuid
from datetime import datetime

from pydantic import BaseModel


class QuestionOptionResponse(BaseModel):
    id: uuid.UUID
    label: str
    text: str
    order: int

    class Config:
        from_attributes = True


class QuestionExplanationResponse(BaseModel):
    correct_rationale: str
    distractors_rationale: dict
    educational_objective: str
    major_takeaway: str
    references: dict | None = None

    class Config:
        from_attributes = True


class QuestionResponse(BaseModel):
    id: uuid.UUID
    stem: str
    system: str
    discipline: str
    exam: str
    difficulty: str
    options: list[QuestionOptionResponse]
    tags: dict | None = None

    class Config:
        from_attributes = True


class QuestionWithExplanationResponse(QuestionResponse):
    explanation: QuestionExplanationResponse | None = None


class AnswerSubmission(BaseModel):
    question_id: uuid.UUID
    selected_option_id: uuid.UUID
    time_spent_seconds: int | None = None
    mode: str = "tutor"


class AnswerResult(BaseModel):
    question_id: uuid.UUID
    is_correct: bool
    correct_option_id: uuid.UUID
    explanation: QuestionExplanationResponse | None = None


class QuestionListParams(BaseModel):
    exam: str | None = None
    system: str | None = None
    discipline: str | None = None
    difficulty: str | None = None
    limit: int = 20
    offset: int = 0
