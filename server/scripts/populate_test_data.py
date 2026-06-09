"""Скрипт для заполнения базы данных тестовыми данными"""
import sys
from pathlib import Path

# Добавляем корневую папку проекта в PYTHONPATH
ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from datetime import datetime, timedelta, date
import random
from sqlalchemy.orm import Session
from server.core.database import SessionLocal
from server.models import (
    User, Role, UserRole, Student, Teacher, Parent, Class, Subject,
    AttendanceLog, MealAccount, MealTransaction, TransactionType,
    Book, LibraryLoan, Key, KeyLog, KeyAction, Schedule,
    Grade, Homework, Notification, NotificationType, Room, Menu
)
from server.scripts.security import PasswordHasher


def populate_test_data():
    db = SessionLocal()

    try:
        print("=" * 50)
        print("📊 НАЧАЛО ЗАПОЛНЕНИЯ ТЕСТОВЫМИ ДАННЫМИ")
        print("=" * 50)

        # ========== 1. ПОЛУЧАЕМ РОЛИ ==========
        roles = {}
        for role_name in ["admin", "teacher", "student", "parent", "deputy", "security", "cashier", "librarian", "director", "staff"]:
            role = db.query(Role).filter_by(name=role_name).first()
            if role:
                roles[role_name] = role

        # ========== 2. КЛАССЫ ==========
        classes_data = [
            {"name": "5А", "grade_level": 5, "letter": "А"},
            {"name": "5Б", "grade_level": 5, "letter": "Б"},
            {"name": "6А", "grade_level": 6, "letter": "А"},
            {"name": "6Б", "grade_level": 6, "letter": "Б"},
            {"name": "7А", "grade_level": 7, "letter": "А"},
            {"name": "7Б", "grade_level": 7, "letter": "Б"},
            {"name": "8А", "grade_level": 8, "letter": "А"},
            {"name": "8Б", "grade_level": 8, "letter": "Б"},
            {"name": "9А", "grade_level": 9, "letter": "А"},
            {"name": "9Б", "grade_level": 9, "letter": "Б"},
            {"name": "10А", "grade_level": 10, "letter": "А"},
            {"name": "11А", "grade_level": 11, "letter": "А"},
        ]

        classes = {}
        for cls_data in classes_data:
            existing = db.query(Class).filter_by(name=cls_data["name"]).first()
            if not existing:
                new_class = Class(
                    name=cls_data["name"],
                    grade_level=cls_data["grade_level"],
                    letter=cls_data["letter"]
                )
                db.add(new_class)
                db.flush()
                classes[cls_data["name"]] = new_class
                print(f"✅ Добавлен класс: {cls_data['name']}")
            else:
                classes[cls_data["name"]] = existing

        # ========== 3. ПРЕДМЕТЫ ==========
        subjects_data = [
            "Математика", "Русский язык", "Литература", "Физика", "Химия",
            "Биология", "История", "Обществознание", "Английский язык",
            "Информатика", "Физкультура", "География"
        ]

        subjects = {}
        for subj_name in subjects_data:
            existing = db.query(Subject).filter_by(name=subj_name).first()
            if not existing:
                new_subj = Subject(name=subj_name)
                db.add(new_subj)
                db.flush()
                subjects[subj_name] = new_subj
                print(f"✅ Добавлен предмет: {subj_name}")
            else:
                subjects[subj_name] = existing

        # ========== 4. УЧИТЕЛЯ ==========
        teachers_data = [
            {"login": "ivanova", "surname": "Иванова", "name": "Мария", "qualification": "Высшая", "experience": 15, "subjects": ["Математика", "Информатика"]},
            {"login": "petrov", "surname": "Петров", "name": "Сергей", "qualification": "Первая", "experience": 8, "subjects": ["Физика", "Математика"]},
            {"login": "sidorova", "surname": "Сидорова", "name": "Ольга", "qualification": "Высшая", "experience": 12, "subjects": ["Русский язык", "Литература"]},
        ]

        teachers = []
        for t_data in teachers_data:
            user = db.query(User).filter_by(login=t_data["login"]).first()
            if not user:
                user = User(
                    login=t_data["login"],
                    password=PasswordHasher.hash_password("teacher123"),
                    surname=t_data["surname"],
                    name=t_data["name"],
                    email=f"{t_data['login']}@school.ru",
                    is_active=True
                )
                db.add(user)
                db.flush()
                print(f"✅ Создан пользователь: {t_data['login']}")

                if "teacher" in roles:
                    db.add(UserRole(user_id=user.id, role_id=roles["teacher"].id))

                teacher = Teacher(
                    user_id=user.id,
                    qualification=t_data["qualification"],
                    experience=t_data["experience"]
                )
                db.add(teacher)
                db.flush()

                for subj_name in t_data["subjects"]:
                    if subj_name in subjects:
                        teacher.subjects.append(subjects[subj_name])

                teachers.append(teacher)
                print(f"✅ Добавлен учитель: {t_data['surname']} {t_data['name']}")
            else:
                teacher = db.query(Teacher).filter_by(user_id=user.id).first()
                if teacher:
                    teachers.append(teacher)

        # ========== 5. УЧЕНИКИ ==========
        students_data = [
            ("Иванов", "Алексей", "5А"), ("Петрова", "Мария", "5А"), ("Сидоров", "Дмитрий", "5Б"),
            ("Козлова", "Анна", "5Б"), ("Морозов", "Артем", "6А"), ("Волкова", "Екатерина", "6А"),
        ]

        students = []
        for i, (surname, name, class_name) in enumerate(students_data, start=1):
            login = f"{surname.lower()}_{i}"
            user = db.query(User).filter_by(login=login).first()
            if not user:
                user = User(
                    login=login,
                    password=PasswordHasher.hash_password("student123"),
                    surname=surname,
                    name=name,
                    email=f"{login}@student.ru",
                    is_active=True
                )
                db.add(user)
                db.flush()

                if "student" in roles:
                    db.add(UserRole(user_id=user.id, role_id=roles["student"].id))

                class_obj = classes.get(class_name)
                student = Student(
                    user_id=user.id,
                    class_id=class_obj.id if class_obj else None,
                    birth_date=date.today() - timedelta(days=random.randint(10*365, 15*365)),
                    enrollment_date=date.today() - timedelta(days=random.randint(30, 365))
                )
                db.add(student)
                db.flush()

                meal_account = MealAccount(user_id=user.id, balance=random.uniform(50, 500))
                db.add(meal_account)

                students.append(student)
                print(f"✅ Добавлен ученик: {surname} {name} ({class_name})")
            else:
                student = db.query(Student).filter_by(user_id=user.id).first()
                if student:
                    students.append(student)

        # ========== 6. РОДИТЕЛИ ==========
        parents_data = [
            {"login": "ivanov_p", "surname": "Иванов", "name": "Павел", "child_index": 0},
            {"login": "petrova_p", "surname": "Петрова", "name": "Елена", "child_index": 1},
            {"login": "sidorov_p", "surname": "Сидоров", "name": "Дмитрий", "child_index": 2},
        ]

        for p_data in parents_data:
            user = db.query(User).filter_by(login=p_data["login"]).first()
            if not user:
                user = User(
                    login=p_data["login"],
                    password=PasswordHasher.hash_password("parent123"),
                    surname=p_data["surname"],
                    name=p_data["name"],
                    email=f"{p_data['login']}@parent.ru",
                    is_active=True
                )
                db.add(user)
                db.flush()

                if "parent" in roles:
                    db.add(UserRole(user_id=user.id, role_id=roles["parent"].id))

                parent = Parent(user_id=user.id)
                db.add(parent)
                db.flush()

                if p_data["child_index"] < len(students):
                    parent.students.append(students[p_data["child_index"]])
                    print(f"✅ Добавлен родитель: {p_data['surname']} {p_data['name']}")

        # ========== 7. КНИГИ ==========
        print("\n📚 Создание книг...")
        books_data = [
            {"title": "Мастер и Маргарита", "author": "М.А. Булгаков", "quantity": 5},
            {"title": "Преступление и наказание", "author": "Ф.М. Достоевский", "quantity": 4},
            {"title": "Война и мир", "author": "Л.Н. Толстой", "quantity": 6},
        ]

        books = []
        for b_data in books_data:
            existing = db.query(Book).filter_by(title=b_data["title"]).first()
            if not existing:
                book = Book(
                    title=b_data["title"],
                    author=b_data["author"],
                    quantity_total=b_data["quantity"],
                    quantity_available=b_data["quantity"]
                )
                db.add(book)
                db.flush()
                books.append(book)
                print(f"  - Добавлена книга: {b_data['title']}")
            else:
                books.append(existing)

        db.commit()

        print("\n" + "=" * 50)
        print("✅ БАЗА ДАННЫХ УСПЕШНО ЗАПОЛНЕНА ТЕСТОВЫМИ ДАННЫМИ!")
        print("=" * 50)
        print(f"\n📊 ИТОГО:")
        print(f"  - Пользователей: {db.query(User).count()}")
        print(f"  - Учеников: {db.query(Student).count()}")
        print(f"  - Учителей: {db.query(Teacher).count()}")
        print(f"  - Классов: {db.query(Class).count()}")
        print(f"  - Предметов: {db.query(Subject).count()}")
        print(f"  - Книг: {db.query(Book).count()}")

    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    populate_test_data()