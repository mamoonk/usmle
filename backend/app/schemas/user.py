import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    name: str
    is_verified: bool
    target_exam: str | None = None
    test_date: datetime | None = None
    weekly_hours: float | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    name: str | None = None
    target_exam: str | None = None
    test_date: datetime | None = None
    weekly_hours: float | None = None
