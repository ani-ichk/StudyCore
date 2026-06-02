from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class HomeworkBase(BaseModel):
    class_id: int
    subject_id: int
    description: str
    deadline: datetime


class HomeworkCreate(HomeworkBase):
    pass


class HomeworkResponse(HomeworkBase):
    id: int
    teacher_id: int
    created_at: datetime
    teacher_name: Optional[str] = None
    subject_name: Optional[str] = None
    class_name: Optional[str] = None

    class Config:
        from_attributes = True