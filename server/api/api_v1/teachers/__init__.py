from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from server.core import get_db
from server.api.api_v1.auth.dependencies import get_current_user, require_roles
from server.models import User, Teacher, Class, Subject
from pydantic import BaseModel

router = APIRouter()


class TeacherInfoResponse(BaseModel):
    user_id: int
    qualification: Optional[str] = None
    experience: Optional[int] = None
    subjects: List[str] = []

    class Config:
        from_attributes = True


@router.get("/{user_id}", response_model=TeacherInfoResponse)
async def get_teacher_info(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    user_roles = [role.name for role in current_user.roles]

    if current_user.id != user_id and "admin" not in user_roles and "teacher" not in user_roles:
        raise HTTPException(status_code=403, detail="Нет доступа")

    teacher = db.query(Teacher).filter(Teacher.user_id == user_id).first()
    if not teacher:
        return TeacherInfoResponse(user_id=user_id)

    subjects = [s.name for s in teacher.subjects] if teacher.subjects else []

    return TeacherInfoResponse(
        user_id=user_id,
        qualification=teacher.qualification,
        experience=teacher.experience,
        subjects=subjects
    )


@router.get("/{user_id}/class")
async def get_teacher_class(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    user_roles = [role.name for role in current_user.roles]

    if current_user.id != user_id and "admin" not in user_roles and "deputy" not in user_roles:
        raise HTTPException(status_code=403, detail="Нет доступа")

    teacher = db.query(Teacher).filter(Teacher.user_id == user_id).first()
    if not teacher:
        return None

    class_obj = db.query(Class).filter(Class.class_teacher_id == teacher.id).first()
    if class_obj:
        return {
            "id": class_obj.id,
            "name": class_obj.name,
            "grade_level": class_obj.grade_level,
            "letter": class_obj.letter,
            "students_count": len(class_obj.students),
            "classroom": class_obj.classroom.number if class_obj.classroom else None
        }
    return None


@router.get("/{user_id}/subjects", response_model=List[str])
async def get_teacher_subjects(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    teacher = db.query(Teacher).filter(Teacher.user_id == user_id).first()
    if not teacher:
        return []

    return [s.name for s in teacher.subjects] if teacher.subjects else []