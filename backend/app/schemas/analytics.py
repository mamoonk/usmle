from pydantic import BaseModel


class PeerComparisonItem(BaseModel):
    metric: str
    user_value: float
    peer_average: float
    percentile: int
    best: float


class PeerComparisonResponse(BaseModel):
    exam: str
    comparisons: list[PeerComparisonItem]


class SystemAccuracyTrend(BaseModel):
    system: str
    current_accuracy: float
    previous_accuracy: float
    change: float


class TrendPoint(BaseModel):
    week: str
    accuracy: float
    predicted_score: float | None = None
    questions_done: int


class PerformanceTrendsResponse(BaseModel):
    weekly_trends: list[TrendPoint]
    system_breakdown: list[SystemAccuracyTrend]
    overall_accuracy: float
    total_questions_done: int
