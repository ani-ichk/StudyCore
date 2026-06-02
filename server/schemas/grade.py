from pydantic import BaseModel
from datetime import date
from typing import Optional


class GradeBase(BaseModel):
    student_id: int
    subject_id: int
    value: int
    comment: Optional[str] = None


class GradeCreate(GradeBase):
    pass


class GradeResponse(GradeBase):
    id: int
    date: date
    teacher_id: int
    teacher_name: Optional[str] = None
    subject_name: Optional[str] = None
    student_name: Optional[str] = None

    class Config:
        from_attributes = True