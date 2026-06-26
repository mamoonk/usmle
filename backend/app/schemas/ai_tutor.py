import uuid
from datetime import datetime

from pydantic import BaseModel


class ExplainRequest(BaseModel):
    user_answer: str | None = None


class Citation(BaseModel):
    question_id: str
    question_stem: str
    source: str


class ExplainResponse(BaseModel):
    question_id: str
    stem: str
    correct_answer: str
    correct_rationale: str
    distractors_rationale: dict
    educational_objective: str
    major_takeaway: str
    references: dict | None = None
    confidence: str


class QueryRequest(BaseModel):
    query: str
    context_question_ids: list[str] | None = None


class QueryResponse(BaseModel):
    response: str
    citations: list[Citation]
    confidence: str
    interaction_id: str


class SummarizeRequest(BaseModel):
    topic: str
    system: str | None = None


class SummarizeResponse(BaseModel):
    topic: str
    summary: str
    key_points: list[str]
    confidence: str


class FlagRequest(BaseModel):
    response_id: str
    issue_type: str


class FlagResponse(BaseModel):
    detail: str


class EvalMetricsResponse(BaseModel):
    total_evaluations: int
    average_accuracy: float
    by_question: list[dict]


class InteractionHistoryItem(BaseModel):
    id: str
    interaction_type: str
    query: str | None = None
    response: str
    confidence: str | None = None
    user_rating: int | None = None
    created_at: datetime


class InteractionHistoryResponse(BaseModel):
    interactions: list[InteractionHistoryItem]


class ReviewRequest(BaseModel):
    interaction_id: str
    status: str  # approved, corrected, rejected
    notes: str | None = None


class ReviewResponse(BaseModel):
    detail: str


class FlaggedQueueItem(BaseModel):
    id: str
    user_id: str
    interaction_type: str
    query: str | None = None
    response: str | None = None
    flag_type: str | None = None
    confidence: str | None = None
    citations: dict | None = None
    created_at: str


class FlaggedQueueResponse(BaseModel):
    flagged_items: list[FlaggedQueueItem]
