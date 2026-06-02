from sqlalchemy.orm import Session
from server.models import Notification, NotificationType, Student, Parent, Class

# ПРОВЕРИТЬ НУЖНОСТЬ ФАЙЛА
def notify_parents_of_student(db: Session, student_user_id: int, notif_type: NotificationType, message: str,
                              related_id: int = None, related_type: str = None):
    """Отправить уведомление всем родителям ученика"""
    student = db.query(Student).filter(Student.user_id == student_user_id).first()
    if not student:
        print(f"Студент с user_id {student_user_id} не найден")
        return

    notification = Notification(
        user_id=student_user_id,
        type=notif_type,
        message=message,
        related_id=related_id,
        related_type=related_type
    )
    db.add(notification)

    for parent in student.parents:
        notification = Notification(
            user_id=parent.user_id,
            type=notif_type,
            message=message,
            related_id=related_id,
            related_type=related_type
        )
        db.add(notification)

    db.commit()
    print(f"Уведомление отправлено ученику {student_user_id} и его родителям")


def notify_class_teacher(db: Session, class_id: int, message: str):
    """Отправить уведомление классному руководителю"""
    class_obj = db.query(Class).get(class_id)
    if class_obj and class_obj.class_teacher:
        notification = Notification(
            user_id=class_obj.class_teacher.user_id,
            type=NotificationType.GENERAL,
            message=message
        )
        db.add(notification)
        db.commit()
        print(f"Уведомление отправлено классному руководителю класса {class_obj.name}")


def notify_user(db: Session, user_id: int, notif_type: NotificationType, message: str, related_id: int = None,
                related_type: str = None):
    """Отправить уведомление конкретному пользователю"""
    notification = Notification(
        user_id=user_id,
        type=notif_type,
        message=message,
        related_id=related_id,
        related_type=related_type
    )
    db.add(notification)
    db.commit()
    print(f"Уведомление отправлено пользователю {user_id}")