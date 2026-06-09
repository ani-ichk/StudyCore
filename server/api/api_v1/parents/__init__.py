from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from server.core import get_db
from server.api.api_v1.auth.dependencies import get_current_user, require_roles
from server.models import User, Parent, Student
from pydantic import BaseModel

router = APIRouter()


class ChildResponse(BaseModel):
    user_id: int
    surname: str
    name: str
    patronymic: Optional[str] = None
    class_name: Optional[str] = None
    class_id: Optional[int] = None

    class Config:
        from_attributes = True


@router.get("/{user_id}/children", response_model=List[ChildResponse])
async def get_parent_children(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "parent"]))
):
    user_roles = [role.name for role in current_user.roles]

    if current_user.id != user_id and "admin" not in user_roles:
        raise HTTPException(status_code=403, detail="Нет доступа")

    parent = db.query(Parent).filter(Parent.user_id == user_id).first()
    if not parent:
        return []

    result = []
    for student in parent.students:
        result.append(ChildResponse(
            user_id=student.user_id,
            surname=student.user.surname,
            name=student.user.name,
            patronymic=student.user.patronymic,
            class_name=student.class_.name if student.class_ else None,
            class_id=student.class_id
        ))
    return result


@router.get("/student/{student_id}")
async def get_parents_by_student(
        student_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить родителей ученика по ID ученика"""
    student = db.query(Student).filter(Student.user_id == student_id).first()
    if not student:
        return []

    result = []
    for parent in student.parents:
        result.append({
            "user_id": parent.user_id,
            "surname": parent.user.surname,
            "name": parent.user.name,
            "patronymic": parent.user.patronymic,
            "phone": parent.user.phone,
            "email": parent.user.email
        })
    return result