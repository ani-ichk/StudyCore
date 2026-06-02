from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core import get_db
from api.api_v1.auth.dependencies import get_current_user, require_roles
from models import User, Student
from schemas import StudentInfoResponse

router = APIRouter()


@router.get("/{user_id}", response_model=StudentInfoResponse)
async def get_student_info(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    user_roles = [role.name for role in current_user.roles]

    if current_user.id != user_id and "admin" not in user_roles and "teacher" not in user_roles:
        if "parent" in user_roles:
            parent = current_user.parent_profile
            if parent:
                child_ids = [s.user_id for s in parent.students]
                if user_id not in child_ids:
                    raise HTTPException(status_code=403, detail="Нет доступа")
        else:
            raise HTTPException(status_code=403, detail="Нет доступа")

    student = db.query(Student).filter(Student.user_id == user_id).first()
    if not student:
        return StudentInfoResponse(user_id=user_id)

    class_name = student.class_.name if student.class_ else None

    return StudentInfoResponse(
        user_id=user_id,
        class_name=class_name,
        class_id=student.class_id,
        birth_date=student.birth_date.isoformat() if student.birth_date else None,
        enrollment_date=student.enrollment_date.isoformat() if student.enrollment_date else None
    )