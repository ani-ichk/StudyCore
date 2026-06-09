from pydantic import BaseModel, Field
from datetime import datetime
from datetime import time as time_type
from typing import Optional


class ScheduleBase(BaseModel):
    class_id: int
    subject_id: int
    teacher_id: int
    classroom_id: int
    day_of_week: int = Field(..., ge=1, le=7)
    lesson_number: int = Field(..., ge=1)
    start_time: time_type
    end_time: time_type


class ScheduleCreate(ScheduleBase):
    pass


class ScheduleUpdate(BaseModel):
    subject_id: Optional[int] = None
    teacher_id: Optional[int] = None
    classroom_id: Optional[int] = None
    start_time: Optional[time_type] = None
    end_time: Optional[time_type] = None


class ScheduleResponse(ScheduleBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    subject_name: Optional[str] = None
    teacher_name: Optional[str] = None
    classroom_number: Optional[str] = None

    class Config:
        from_attributes = True