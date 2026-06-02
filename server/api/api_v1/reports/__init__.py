from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime

from server.core import get_db
from server.api.api_v1.auth.dependencies import require_roles, get_current_user
from server.models import User, Class, Teacher, Student, Subject
from pydantic import BaseModel

router = APIRouter()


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


@router.get("/classes-structure", response_model=List[ClassReport])
async def get_classes_structure(
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy", "director"]))
):
    classes = db.query(Class).all()
    result = []

    for cls in classes:
        teacher_name = ""
        teacher_id = None
        if cls.class_teacher:
            teacher_name = f"{cls.class_teacher.user.surname} {cls.class_teacher.user.name}"
            teacher_id = cls.class_teacher.user_id

        students_list = []
        for student in cls.students:
            students_list.append({
                "user_id": student.user_id,
                "surname": student.user.surname,
                "name": student.user.name,
                "patronymic": student.user.patronymic,
                "birth_date": student.birth_date.isoformat() if student.birth_date else None
            })

        result.append(ClassReport(
            id=cls.id,
            name=cls.name,
            grade_level=cls.grade_level or 0,
            letter=cls.letter or "",
            teacher_name=teacher_name,
            teacher_id=teacher_id,
            students_count=len(cls.students),
            classroom=cls.classroom.number if cls.classroom else "-",
            students=students_list
        ))

    return result


@router.get("/teachers-structure", response_model=List[TeacherReport])
async def get_teachers_structure(
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy", "director"]))
):
    teachers = db.query(Teacher).all()
    result = []

    for teacher in teachers:
        subjects = [s.name for s in teacher.subjects] if teacher.subjects else []

        class_teacher_of = None
        for cls in db.query(Class).all():
            if cls.class_teacher_id == teacher.id:
                class_teacher_of = cls.name
                break

        result.append(TeacherReport(
            id=teacher.id,
            user_id=teacher.user_id,
            name=teacher.user.name,
            surname=teacher.user.surname,
            patronymic=teacher.user.patronymic,
            subjects=subjects,
            class_teacher_of=class_teacher_of,
            experience=teacher.experience,
            qualification=teacher.qualification
        ))

    return result


@router.get("/students-structure", response_model=List[StudentReport])
async def get_students_structure(
        class_id: Optional[int] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy", "director", "teacher"]))
):
    query = db.query(Student)

    if class_id:
        query = query.filter(Student.class_id == class_id)

    students = query.all()
    result = []

    for student in students:
        result.append(StudentReport(
            id=student.id,
            user_id=student.user_id,
            name=student.user.name,
            surname=student.user.surname,
            patronymic=student.user.patronymic,
            class_name=student.class_.name if student.class_ else "Не назначен",
            birth_date=student.birth_date.isoformat() if student.birth_date else None
        ))

    return result


@router.get("/export/structure")
async def export_school_structure(
        report_type: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy", "director"]))
):
    import csv
    from io import StringIO
    from fastapi.responses import Response

    output = StringIO()

    if report_type == "classes":
        classes = await get_classes_structure(db, current_user)
        writer = csv.writer(output)
        writer.writerow(
            ["ID", "Название класса", "Параллель", "Литера", "Классный руководитель", "Кол-во учеников", "Кабинет"])
        for cls in classes:
            writer.writerow(
                [cls.id, cls.name, cls.grade_level, cls.letter, cls.teacher_name, cls.students_count, cls.classroom])

    elif report_type == "teachers":
        teachers = await get_teachers_structure(db, current_user)
        writer = csv.writer(output)
        writer.writerow(["ID", "ФИО", "Предметы", "Классный руководитель", "Стаж", "Квалификация"])
        for teacher in teachers:
            writer.writerow([teacher.user_id, f"{teacher.surname} {teacher.name}", ", ".join(teacher.subjects),
                             teacher.class_teacher_of or "-", teacher.experience or "-", teacher.qualification or "-"])

    elif report_type == "students":
        students = await get_students_structure(db, current_user)
        writer = csv.writer(output)
        writer.writerow(["ID", "ФИО", "Класс", "Дата рождения"])
        for student in students:
            writer.writerow(
                [student.user_id, f"{student.surname} {student.name}", student.class_name, student.birth_date or "-"])

    else:
        raise HTTPException(status_code=400, detail="Неверный тип отчета")

    filename = f"school_structure_{report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    return Response(
        content=output.getvalue().encode('utf-8-sig'),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/stats")
async def get_school_stats(
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy", "director"]))
):
    total_students = db.query(Student).count()
    total_teachers = db.query(Teacher).count()
    total_classes = db.query(Class).count()

    return {
        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_classes": total_classes
    }