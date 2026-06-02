from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from core import get_db
from api.api_v1.auth.dependencies import get_current_user, require_roles
from models import User, Parent, Student
from pydantic import BaseModel
from schemas import ChildResponse

router = APIRouter()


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