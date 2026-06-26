import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.pomodoro_service import PomodoroService
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.study_tools import SavedMnemonic

router = APIRouter(prefix="/study", tags=["study"])


class StartSessionRequest(BaseModel):
    focus_minutes: int = 25
    break_minutes: int = 5


class CompletePomodoroRequest(BaseModel):
    session_id: uuid.UUID


class EndSessionRequest(BaseModel):
    session_id: uuid.UUID


class SaveMnemonicRequest(BaseModel):
    title: str
    content: str
    system: str
    drawing_data: dict | None = None


class UpdateMnemonicRequest(BaseModel):
    title: str | None = None
    content: str | None = None
    system: str | None = None
    drawing_data: dict | None = None


@router.post("/pomodoro/start")
async def start_pomodoro(
    data: StartSessionRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = PomodoroService(db)
    session = await service.start_session(user.id, data.focus_minutes, data.break_minutes)
    return {
        "id": session.id,
        "focus_minutes": session.focus_minutes,
        "break_minutes": session.break_minutes,
        "started_at": session.started_at.isoformat(),
    }


@router.post("/pomodoro/complete")
async def complete_pomodoro(
    data: CompletePomodoroRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = PomodoroService(db)
    session = await service.complete_pomodoro(data.session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return {
        "id": session.id,
        "completed_pomodoros": session.completed_pomodoros,
        "total_focus_minutes": session.total_focus_minutes,
    }


@router.post("/pomodoro/end")
async def end_pomodoro(
    data: EndSessionRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = PomodoroService(db)
    session = await service.end_session(data.session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return {
        "id": session.id,
        "completed_pomodoros": session.completed_pomodoros,
        "total_focus_minutes": session.total_focus_minutes,
        "ended_at": session.ended_at.isoformat() if session.ended_at else None,
    }


@router.get("/pomodoro/stats")
async def get_pomodoro_stats(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = PomodoroService(db)
    streak = await service.get_streak(user.id)
    weekly = await service.get_weekly_stats(user.id)
    return {"streak": streak, "weekly": weekly}


@router.get("/mnemonics")
async def list_mnemonics(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(SavedMnemonic)
        .where(SavedMnemonic.user_id == user.id)
        .order_by(SavedMnemonic.updated_at.desc())
    )
    mnemonics = result.scalars().all()
    return [
        {
            "id": m.id,
            "title": m.title,
            "content": m.content,
            "system": m.system,
            "drawing_data": m.drawing_data,
            "created_at": m.created_at.isoformat(),
            "updated_at": m.updated_at.isoformat(),
        }
        for m in mnemonics
    ]


@router.post("/mnemonics", status_code=status.HTTP_201_CREATED)
async def create_mnemonic(
    data: SaveMnemonicRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    mnemonic = SavedMnemonic(
        user_id=user.id,
        title=data.title,
        content=data.content,
        system=data.system,
        drawing_data=data.drawing_data,
    )
    db.add(mnemonic)
    await db.flush()
    return {
        "id": mnemonic.id,
        "title": mnemonic.title,
        "content": mnemonic.content,
        "system": mnemonic.system,
        "drawing_data": mnemonic.drawing_data,
        "created_at": mnemonic.created_at.isoformat(),
        "updated_at": mnemonic.updated_at.isoformat(),
    }


@router.put("/mnemonics/{mnemonic_id}")
async def update_mnemonic(
    mnemonic_id: uuid.UUID,
    data: UpdateMnemonicRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(SavedMnemonic).where(
            SavedMnemonic.id == mnemonic_id, SavedMnemonic.user_id == user.id
        )
    )
    mnemonic = result.scalar_one_or_none()
    if not mnemonic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mnemonic not found")
    if data.title is not None:
        mnemonic.title = data.title
    if data.content is not None:
        mnemonic.content = data.content
    if data.system is not None:
        mnemonic.system = data.system
    if data.drawing_data is not None:
        mnemonic.drawing_data = data.drawing_data
    await db.flush()
    return {
        "id": mnemonic.id,
        "title": mnemonic.title,
        "content": mnemonic.content,
        "system": mnemonic.system,
        "drawing_data": mnemonic.drawing_data,
        "created_at": mnemonic.created_at.isoformat(),
        "updated_at": mnemonic.updated_at.isoformat(),
    }


@router.delete("/mnemonics/{mnemonic_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_mnemonic(
    mnemonic_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(SavedMnemonic).where(
            SavedMnemonic.id == mnemonic_id, SavedMnemonic.user_id == user.id
        )
    )
    mnemonic = result.scalar_one_or_none()
    if not mnemonic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mnemonic not found")
    await db.delete(mnemonic)
    await db.flush()
