from pydantic import BaseModel
from typing import List, Dict, Optional

class ClassReport(BaseModel):
    id: int
    name: str
    grade_level: int
    letter: str
    teacher_name: str
    teacher_id: Optional[int] = None
    students_count: int
    classroom: str
    students: List[Dict] = []


class TeacherReport(BaseModel):
    id: int
    user_id: int
    name: str
    surname: str
    patronymic: Optional[str] = None
    subjects: List[str]
    class_teacher_of: Optional[str] = None
    experience: Optional[int] = None
    qualification: Optional[str] = None


class StudentReport(BaseModel):
    id: int
    user_id: int
    name: str
    surname: str
    patronymic: Optional[str] = None
    class_name: str
    birth_date: Optional[str] = None