from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict

from server.core import get_db
from server.api.api_v1.auth.dependencies import get_current_user, require_roles
from server.models import Subject, Teacher, User
from pydantic import BaseModel


class SubjectResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class TeacherSubjectResponse(BaseModel):
    id: int
    surname: str
    name: str
    patronymic: str | None = None

    class Config:
        from_attributes = True


router = APIRouter()


@router.get("/", response_model=List[SubjectResponse])
async def get_all_subjects(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить список всех предметов"""
    subjects = db.query(Subject).order_by(Subject.name).all()
    return subjects


@router.get("/list", response_model=List[SubjectResponse])
async def get_subjects_list(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить список предметов (упрощенный)"""
    subjects = db.query(Subject).order_by(Subject.name).all()
    return subjects


@router.get("/{subject_id}/teachers", response_model=List[TeacherSubjectResponse])
async def get_teachers_by_subject(
        subject_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить учителей, которые ведут данный предмет"""
    subject = db.query(Subject).get(subject_id)
    if not subject:
        raise HTTPException(status_code=404, detail="Предмет не найден")

    result = []
    for teacher in subject.teachers:
        result.append({
            "id": teacher.user_id,
            "surname": teacher.user.surname,
            "name": teacher.user.name,
            "patronymic": teacher.user.patronymic
        })
    return result