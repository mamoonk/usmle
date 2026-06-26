import uuid
from datetime import datetime

from pydantic import BaseModel


class CcsActionResponse(BaseModel):
    id: uuid.UUID
    action_type: str
    description: str
    category: str
    is_correct: bool
    order: int

    class Config:
        from_attributes = True


class CcsCaseListItem(BaseModel):
    id: uuid.UUID
    title: str
    presenting_complaint: str
    case_duration_minutes: int

    class Config:
        from_attributes = True


class CcsCaseDetail(BaseModel):
    id: uuid.UUID
    title: str
    presenting_complaint: str
    history: str
    vital_signs: dict
    physical_exam: str
    expected_diagnosis: str
    case_duration_minutes: int
    actions: list[CcsActionResponse]

    class Config:
        from_attributes = True


class StartSessionRequest(BaseModel):
    case_id: uuid.UUID


class SessionActionRequest(BaseModel):
    action_type: str
    action_text: str


class SessionActionResponse(BaseModel):
    id: uuid.UUID
    action_type: str
    action_text: str
    time_elapsed_seconds: int
    is_correct: bool
    created_at: datetime
    result_available_at_minutes: int | None = None
    result_text: str | None = None

    class Config:
        from_attributes = True


class CcsSessionResponse(BaseModel):
    id: uuid.UUID
    case_id: uuid.UUID
    status: str
    score: int
    started_at: datetime
    completed_at: datetime | None = None
    elapsed_seconds: int = 0

    class Config:
        from_attributes = True


class CcsSessionDetail(BaseModel):
    id: uuid.UUID
    case_id: uuid.UUID
    status: str
    score: int
    started_at: datetime
    completed_at: datetime | None = None
    elapsed_seconds: int = 0
    simulated_time_minutes: int = 0
    current_vitals: dict | None = None
    case: CcsCaseDetail | None = None
    actions: list[SessionActionResponse] = []

    class Config:
        from_attributes = True


class AdvanceTimeRequest(BaseModel):
    minutes: int


class AdvanceTimeResponse(BaseModel):
    simulated_time_minutes: int
    new_results: list[SessionActionResponse]
    current_vitals: dict
    status: str


class CompleteCaseResponse(BaseModel):
    session_id: uuid.UUID
    final_score: int
    status: str
    total_actions: int
    correct_actions: int
    incorrect_actions: int
    time_taken_seconds: int
    expected_diagnosis: str | None = None
    diagnosis_matched: bool = False


class CcsScoreBreakdown(BaseModel):
    base_score: int = 200
    incorrect_action_penalty: int = 0
    timely_action_bonus: int = 0
    missed_critical_action_penalty: int = 0
    time_bonus: int = 0
    diagnosis_bonus: int = 0
    final_score: int = 0
