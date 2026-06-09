from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from server.core import get_db
from server.api.api_v1.auth.dependencies import require_roles, get_current_user
from server.models import User, Class, Student, Teacher, Room
from pydantic import BaseModel

router = APIRouter()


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


@router.get("/list", response_model=List[ClassResponse])
async def get_classes_list(
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy", "director"]))
):
    classes = db.query(Class).all()
    result = []
    for cls in classes:
        teacher_name = None
        if cls.class_teacher:
            teacher_name = f"{cls.class_teacher.user.surname} {cls.class_teacher.user.name}"

        classroom_name = None
        if cls.classroom:
            classroom_name = cls.classroom.number

        result.append(ClassResponse(
            id=cls.id,
            name=cls.name,
            grade_level=cls.grade_level or 0,
            letter=cls.letter or "",
            teacher_name=teacher_name,
            teacher_id=cls.class_teacher_id,
            students_count=len(cls.students),
            classroom=classroom_name,
            classroom_id=cls.classroom_id
        ))
    return result


@router.get("/{class_id}", response_model=ClassResponse)
async def get_class_details(
        class_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy"]))
):
    cls = db.query(Class).get(class_id)
    if not cls:
        raise HTTPException(status_code=404, detail="Класс не найден")

    teacher_name = None
    if cls.class_teacher:
        teacher_name = f"{cls.class_teacher.user.surname} {cls.class_teacher.user.name}"

    classroom_name = None
    if cls.classroom:
        classroom_name = cls.classroom.number

    return ClassResponse(
        id=cls.id,
        name=cls.name,
        grade_level=cls.grade_level or 0,
        letter=cls.letter or "",
        teacher_name=teacher_name,
        teacher_id=cls.class_teacher_id,
        students_count=len(cls.students),
        classroom=classroom_name,
        classroom_id=cls.classroom_id
    )


@router.get("/{class_id}/students", response_model=List[StudentInClassResponse])
async def get_class_students(
        class_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy", "teacher"]))
):
    cls = db.query(Class).get(class_id)
    if not cls:
        raise HTTPException(status_code=404, detail="Класс не найден")

    result = []
    for student in cls.students:
        result.append(StudentInClassResponse(
            user_id=student.user_id,
            surname=student.user.surname,
            name=student.user.name,
            patronymic=student.user.patronymic,
            birth_date=student.birth_date.isoformat() if student.birth_date else None
        ))
    return result


@router.post("/", response_model=ClassResponse, status_code=status.HTTP_201_CREATED)
async def create_class(
        class_data: ClassCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy"]))
):
    existing = db.query(Class).filter(Class.name == class_data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Класс с именем '{class_data.name}' уже существует")

    new_class = Class(
        name=class_data.name,
        grade_level=class_data.grade_level,
        letter=class_data.letter,
        class_teacher_id=class_data.class_teacher_id,
        classroom_id=class_data.classroom_id
    )
    db.add(new_class)
    db.commit()
    db.refresh(new_class)

    teacher_name = None
    if new_class.class_teacher:
        teacher_name = f"{new_class.class_teacher.user.surname} {new_class.class_teacher.user.name}"

    return ClassResponse(
        id=new_class.id,
        name=new_class.name,
        grade_level=new_class.grade_level,
        letter=new_class.letter,
        teacher_name=teacher_name,
        teacher_id=new_class.class_teacher_id,
        students_count=0,
        classroom=None,
        classroom_id=new_class.classroom_id
    )


@router.put("/{class_id}", response_model=ClassResponse)
async def update_class(
        class_id: int,
        class_data: ClassUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy"]))
):
    """Обновить информацию о классе"""
    cls = db.query(Class).get(class_id)
    if not cls:
        raise HTTPException(status_code=404, detail="Класс не найден")

    if class_data.name is not None:
        cls.name = class_data.name
    if class_data.grade_level is not None:
        cls.grade_level = class_data.grade_level
    if class_data.letter is not None:
        cls.letter = class_data.letter
    if class_data.class_teacher_id is not None:
        cls.class_teacher_id = class_data.class_teacher_id
    if class_data.classroom_id is not None:
        cls.classroom_id = class_data.classroom_id

    db.commit()
    db.refresh(cls)

    teacher_name = None
    if cls.class_teacher:
        teacher_name = f"{cls.class_teacher.user.surname} {cls.class_teacher.user.name}"

    return ClassResponse(
        id=cls.id,
        name=cls.name,
        grade_level=cls.grade_level,
        letter=cls.letter,
        teacher_name=teacher_name,
        teacher_id=cls.class_teacher_id,
        students_count=len(cls.students),
        classroom=cls.classroom.number if cls.classroom else None,
        classroom_id=cls.classroom_id
    )


@router.delete("/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_class(
        class_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy"]))
):
    cls = db.query(Class).get(class_id)
    if not cls:
        raise HTTPException(status_code=404, detail="Класс не найден")

    for student in cls.students:
        student.class_id = None

    db.delete(cls)
    db.commit()
    return None


@router.post("/{class_id}/students")
async def add_student_to_class(
        class_id: int,
        request: AddStudentToClassRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy"]))
):
    cls = db.query(Class).get(class_id)
    if not cls:
        raise HTTPException(status_code=404, detail="Класс не найден")

    student = db.query(Student).filter(Student.user_id == request.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Ученик не найден")

    student.class_id = class_id
    db.commit()

    return {"message": "Ученик добавлен в класс"}


@router.delete("/{class_id}/students/{student_id}")
async def remove_student_from_class(
        class_id: int,
        student_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy"]))
):
    student = db.query(Student).filter(Student.user_id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Ученик не найден")

    if student.class_id != class_id:
        raise HTTPException(status_code=400, detail="Ученик не принадлежит этому классу")

    student.class_id = None
    db.commit()

    return {"message": "Ученик удален из класса"}


@router.post("/{class_id}/teacher")
async def assign_class_teacher(
        class_id: int,
        teacher_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy"]))
):
    cls = db.query(Class).get(class_id)
    if not cls:
        raise HTTPException(status_code=404, detail="Класс не найден")

    teacher = db.query(Teacher).filter(Teacher.user_id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Учитель не найден")

    cls.class_teacher_id = teacher.id
    db.commit()

    return {"message": "Классный руководитель назначен"}