import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.ccs import (
    CcsCaseListItem, CcsCaseDetail, CcsActionResponse,
    StartSessionRequest, SessionActionRequest, SessionActionResponse,
    CcsSessionResponse, CcsSessionDetail, CompleteCaseResponse,
    AdvanceTimeRequest, AdvanceTimeResponse,
)
from app.services.ccs_service import CcsService
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/ccs", tags=["ccs"])


@router.get("/cases", response_model=dict)
async def list_cases(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CcsService(db)
    cases = await service.list_cases()
    items = [
        CcsCaseListItem(
            id=c.id,
            title=c.title,
            presenting_complaint=c.presenting_complaint,
            case_duration_minutes=c.case_duration_minutes,
        )
        for c in cases
    ]
    return {"items": items, "total": len(items)}


@router.get("/cases/{case_id}", response_model=CcsCaseDetail)
async def get_case(
    case_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CcsService(db)
    case = await service.get_case_by_id(case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")

    return CcsCaseDetail(
        id=case.id,
        title=case.title,
        presenting_complaint=case.presenting_complaint,
        history=case.history,
        vital_signs=case.vital_signs,
        physical_exam=case.physical_exam,
        expected_diagnosis=case.expected_diagnosis,
        case_duration_minutes=case.case_duration_minutes,
        actions=[
            CcsActionResponse(
                id=a.id,
                action_type=a.action_type,
                description=a.description,
                category=a.category,
                is_correct=a.is_correct,
                order=a.order,
            )
            for a in case.actions
        ],
    )


@router.post("/sessions", response_model=CcsSessionResponse)
async def start_session(
    data: StartSessionRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CcsService(db)
    try:
        session = await service.start_case(user_id=user.id, case_id=data.case_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return CcsSessionResponse(
        id=session.id,
        case_id=session.case_id,
        status=session.status.value,
        score=session.score,
        started_at=session.started_at,
        completed_at=session.completed_at,
        elapsed_seconds=0,
    )


@router.get("/sessions/{session_id}", response_model=CcsSessionDetail)
async def get_session(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CcsService(db)
    try:
        state = await service.get_session_state(session_id, user.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return CcsSessionDetail(**state)


@router.post("/sessions/{session_id}/actions", response_model=CcsSessionDetail)
async def submit_action(
    session_id: uuid.UUID,
    data: SessionActionRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CcsService(db)
    try:
        state = await service.submit_action(
            session_id=session_id,
            user_id=user.id,
            action_type=data.action_type,
            action_text=data.action_text,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST if "completed" in str(e) else status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )

    return CcsSessionDetail(**state)


@router.post("/sessions/{session_id}/advance", response_model=AdvanceTimeResponse)
async def advance_time(
    session_id: uuid.UUID,
    data: AdvanceTimeRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    if data.minutes < 1 or data.minutes > 1440:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail="minutes must be between 1 and 1440")
    service = CcsService(db)
    try:
        result = await service.advance_time(session_id, user.id, data.minutes)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST if "completed" in str(e) else status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    return AdvanceTimeResponse(**result)


@router.post("/sessions/{session_id}/complete", response_model=CompleteCaseResponse)
async def complete_case(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CcsService(db)
    try:
        result = await service.complete_case(session_id, user.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return CompleteCaseResponse(**result)
