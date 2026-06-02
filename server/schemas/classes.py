from pydantic import BaseModel
from typing import Optional

class ClassCreate(BaseModel):
    name: str
    grade_level: int
    letter: str
    class_teacher_id: Optional[int] = None
    classroom_id: Optional[int] = None


class ClassUpdate(BaseModel):
    name: Optional[str] = None
    grade_level: Optional[int] = None
    letter: Optional[str] = None
    class_teacher_id: Optional[int] = None
    classroom_id: Optional[int] = None


class ClassResponse(BaseModel):
    id: int
    name: str
    grade_level: int
    letter: str
    teacher_name: Optional[str] = None
    teacher_id: Optional[int] = None
    students_count: int
    classroom: Optional[str] = None
    classroom_id: Optional[int] = None

    class Config:
        from_attributes = True


class StudentInClassResponse(BaseModel):
    user_id: int
    surname: str
    name: str
    patronymic: Optional[str] = None
    birth_date: Optional[str] = None

    class Config:
        from_attributes = True


class AddStudentToClassRequest(BaseModel):
    student_id: int