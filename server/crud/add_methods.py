from server.models import (User, UserRole, Student, Parent, Grade, Homework, AttendanceLog, Notification,
                           NotificationType, Role, MealAccount, Class, Subject)
from server.scripts import PasswordHasher
# from .read_methods import check_schedule_conflicts_simple  # Временно отключаем


def add_user(session, login, password, surname, name, role_names, patronymic=None,
             phone=None, email=None, is_active=True, **kwargs):
    """Добавить нового пользователя с хэшированием пароля"""
    # Хэшируем пароль
    # Проверка несовместимых ролей
    if "student" in role_names and "parent" in role_names:
        raise ValueError("Ученик не может быть родителем")

    if "teacher" in role_names and "student" in role_names:
        raise ValueError("Учитель не может быть учеником")

    if "admin" in role_names and len(role_names) > 1:
        raise ValueError("Администратор не может иметь другие роли")
    hashed_password = PasswordHasher.hash_password(password)

    user = User(
        login=login,
        password=hashed_password,
        surname=surname,
        name=name,
        patronymic=patronymic,
        phone=phone,
        email=email,
        is_active=is_active,
        **kwargs
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def add_user_with_roles(session, login, password, surname, name, role_names,
                        patronymic=None, phone=None, email=None, **kwargs):
    """
    Добавить пользователя с назначением ролей

    Args:
        role_names: список названий ролей ['student', 'teacher'] и т.д.
    """
    # Хэшируем пароль
    from server.scripts.security import PasswordHasher
    hashed_password = PasswordHasher.hash_password(password)

    # Создаем пользователя
    user = User(
        login=login,
        password=hashed_password,
        surname=surname,
        name=name,
        patronymic=patronymic,
        phone=phone,
        email=email,
        is_active=True,
        **kwargs
    )
    session.add(user)
    session.flush()  # Получаем ID пользователя

    # Назначаем роли
    for role_name in role_names:
        role = session.query(Role).filter_by(name=role_name).first()
        if role:
            from server.models import UserRole
            user_role = UserRole(user_id=user.id, role_id=role.id)
            session.add(user_role)

    session.commit()
    session.refresh(user)
    return user


def add_student_with_account(session, user_id, class_id, initial_balance=0.0):
    """Добавить студента с созданием счета для питания"""
    student = Student(user_id=user_id, class_id=class_id)
    session.add(student)
    session.flush()  # Получаем ID студента

    # Создаем счет для питания
    meal_account = MealAccount(
        student_id=student.id,
        balance=initial_balance
    )
    session.add(meal_account)

    session.commit()
    session.refresh(student)
    return student


def add_role_to_user(session, user_id, role_id):
    """Добавить роль пользователю"""
    existing = session.query(UserRole).filter_by(user_id=user_id, role_id=role_id).first()
    if existing:
        return existing
    user_role = UserRole(user_id=user_id, role_id=role_id)
    session.add(user_role)
    return user_role


def add_student(session, user_id, class_id):
    """Добавить студента"""
    student = Student(user_id=user_id, class_id=class_id)
    session.add(student)
    session.commit()
    session.refresh(student)
    return student


def add_parent(session, user_id):
    """Добавить родителя"""
    parent = Parent(user_id=user_id)
    session.add(parent)
    session.commit()
    session.refresh(parent)
    return parent


def add_grade(session, student_id, subject_id, teacher_id, value, comment=None):
    """Добавить оценку"""
    grade = Grade(
        student_id=student_id,
        subject_id=subject_id,
        teacher_id=teacher_id,
        value=value,
        comment=comment
    )
    session.add(grade)
    session.commit()
    session.refresh(grade)
    return grade


def add_homework(session, class_id, subject_id, teacher_id, description, deadline):
    """Добавить домашнее задание"""
    homework = Homework(
        class_id=class_id,
        subject_id=subject_id,
        teacher_id=teacher_id,
        description=description,
        deadline=deadline
    )
    session.add(homework)
    session.commit()
    session.refresh(homework)
    return homework


def add_attendance_log(session, user_id, event_type):
    """Добавить запись о посещении"""
    attendance = AttendanceLog(
        user_id=user_id,
        event_type=event_type
    )
    session.add(attendance)
    session.commit()
    session.refresh(attendance)
    return attendance


def add_notification(session, user_id, notification_type, message):
    """Добавить уведомление"""
    notification = Notification(
        user_id=user_id,
        type=notification_type,
        message=message
    )
    session.add(notification)
    session.commit()
    session.refresh(notification)
    return notification


# Функция add_schedule временно отключена
# def add_schedule(session, class_id, subject_id, teacher_id, classroom_id,
#                  day_of_week, lesson_number, start_time=None, end_time=None,
#                  exclude_schedule_id=None):
#     """Добавить запись в расписание с проверкой конфликтов"""
#     ... (закомментировано)


# def _notify_schedule_change(session, schedule):
#     """Отправить уведомления об изменении расписания"""
#     ... (закомментировано)