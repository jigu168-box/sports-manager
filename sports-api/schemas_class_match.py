from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional, List, Any

class ClassMatchBase(BaseModel):
    title: str
    grade: str
    match_date: date
    start_time: Optional[str] = None
    venue: Optional[str] = None
    participants: Optional[List[str]] = None
    description: Optional[str] = None
    status: Optional[str] = "scheduled"

class ClassMatchCreate(ClassMatchBase):
    pass

class ClassMatchUpdate(BaseModel):
    title: Optional[str] = None
    grade: Optional[str] = None
    match_date: Optional[date] = None
    start_time: Optional[str] = None
    venue: Optional[str] = None
    participants: Optional[List[str]] = None
    description: Optional[str] = None
    status: Optional[str] = None

class ClassMatchInDB(ClassMatchBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ClassMatchCalendar(BaseModel):
    date: str
    total_matches: int
    matches: List[ClassMatchInDB]

# 走马灯通知模式
class ClassMatchNoticeBase(BaseModel):
    content: str
    priority: Optional[int] = 0
    is_active: Optional[int] = 1
    expires_at: Optional[datetime] = None

class ClassMatchNoticeCreate(ClassMatchNoticeBase):
    pass

class ClassMatchNoticeUpdate(BaseModel):
    content: Optional[str] = None
    priority: Optional[int] = None
    is_active: Optional[int] = None
    expires_at: Optional[datetime] = None

class ClassMatchNoticeInDB(ClassMatchNoticeBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
