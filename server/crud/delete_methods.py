from server.models import (User, Grade, Homework, Notification,
                           Student, Parent, MealAccount, MealTransaction, AttendanceLog, UserRole)

def delete_user(session, user_id):
    """Полное удаление пользователя со всеми связанными данными"""
    user = session.query(User).get(user_id)
    if not user:
        return False

    # 1. Удаляем роли пользователя
    session.query(UserRole).filter(UserRole.user_id == user_id).delete()

    # 2. Удаляем записи посещаемости
    session.query(AttendanceLog).filter(AttendanceLog.user_id == user_id).delete()

    # 3. Удаляем уведомления
    session.query(Notification).filter(Notification.user_id == user_id).delete()

    # 4. Удаляем профиль студента и связанные данные
    student = session.query(Student).filter(Student.user_id == user_id).first()
    if student:
        # Удаляем транзакции питания
        if student.meal_account:
            session.query(MealTransaction).filter(MealTransaction.account_id == student.meal_account.id).delete()
            session.delete(student.meal_account)
        # Удаляем оценки
        session.query(Grade).filter(Grade.student_id == student.id).delete()
        # Удаляем домашние задания
        session.query(Homework).filter(Homework.student_id == student.id).delete()
        session.delete(student)

    # 5. Удаляем профиль учителя
    teacher = session.query(Teacher).filter(Teacher.user_id == user_id).first() if 'Teacher' in dir() else None
    if teacher:
        session.delete(teacher)

    # 6. Удаляем профиль родителя
    parent = session.query(Parent).filter(Parent.user_id == user_id).first()
    if parent:
        # Очищаем связи с детьми
        parent.students = []
        session.delete(parent)

    # 7. Удаляем самого пользователя
    session.delete(user)

    session.commit()
    return True




def delete_grade(session, grade_id):
    """Удалить оценку"""
    grade = session.query(Grade).get(grade_id)
    if grade:
        session.delete(grade)
        session.commit()
        return True
    return False



def delete_homework(session, homework_id):
    """Удалить домашнее задание"""
    homework = session.query(Homework).get(homework_id)
    if homework:
        session.delete(homework)
        session.commit()
        return True
    return False


def delete_notification(session, notification_id):
    """Удалить уведомление"""
    notification = session.query(Notification).get(notification_id)
    if notification:
        session.delete(notification)
        session.commit()
        return True
    return False
