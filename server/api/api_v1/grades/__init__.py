from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from server.core import get_db
from server.schemas import GradeCreate, GradeResponse
from server.crud import add_grade, get_student_grades
from server.api.api_v1.auth.dependencies import require_roles
from server.models import User, Student, Subject

router = APIRouter(prefix="/grades", tags=["grades"])


@router.get("/student/{student_id}", response_model=List[GradeResponse])
async def get_student_grades_endpoint(
        student_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "teacher", "student", "parent"]))
):
    """Получить оценки студента"""
    grades = get_student_grades(db, student_id)

    result = []
    for grade in grades:
        subject = db.query(Subject).get(grade.subject_id)
        student = db.query(Student).get(grade.student_id)
        result.append(GradeResponse(
            id=grade.id,
            student_id=grade.student_id,
            subject_id=grade.subject_id,
            teacher_id=grade.teacher_id,
            value=grade.value,
            comment=grade.comment,
            date=grade.date,
            subject_name=subject.name if subject else None,
            student_name=f"{student.user.surname} {student.user.name}" if student and student.user else None,
            teacher_name=None
        ))
    return result


@router.post("/", response_model=GradeResponse, status_code=201)
async def create_grade(
        grade_data: GradeCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "teacher"]))
):
    """Выставить оценку"""
    grade = add_grade(
        session=db,
        student_id=grade_data.student_id,
        subject_id=grade_data.subject_id,
        teacher_id=current_user.id,
        value=grade_data.value,
        comment=grade_data.comment
    )
    db.commit()
    db.refresh(grade)

    subject = db.query(Subject).get(grade.subject_id)
    student = db.query(Student).get(grade.student_id)

    return GradeResponse(
        id=grade.id,
        student_id=grade.student_id,
        subject_id=grade.subject_id,
        teacher_id=grade.teacher_id,
        value=grade.value,
        comment=grade.comment,
        date=grade.date,
        subject_name=subject.name if subject else None,
        student_name=f"{student.user.surname} {student.user.name}" if student and student.user else None,
        teacher_name=None
    )