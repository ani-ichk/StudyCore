from datetime import datetime
from server.models import User, Grade, Notification, Student, MealTransaction, TransactionType, MealAccount


def update_user(session, user_id, **kwargs):
    """Обновить данные пользователя"""
    user = session.query(User).get(user_id)
    if user:
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        session.commit()
        session.refresh(user)
    return user


def update_grade(session, grade_id, **kwargs):
    """Обновить оценку"""
    grade = session.query(Grade).get(grade_id)
    if grade:
        for key, value in kwargs.items():
            if hasattr(grade, key):
                setattr(grade, key, value)
        session.commit()
        session.refresh(grade)
    return grade


def mark_notification_as_read(session, notification_id):
    """Пометить уведомление как прочитанное"""
    notification = session.query(Notification).get(notification_id)
    if notification:
        notification.is_read = True
        session.commit()
    return notification


def get_meal_balance(session, user_id):
    """Получить баланс питания"""
    student = session.query(Student).filter_by(user_id=user_id).first()
    if student and student.meal_account:
        return student.meal_account.balance
    return 0.0


def get_meal_transactions(session, user_id, limit=50):
    """Получить историю транзакций питания"""
    student = session.query(Student).filter_by(user_id=user_id).first()
    if not student or not student.meal_account:
        return []

    return session.query(MealTransaction).filter_by(
        account_id=student.meal_account.id
    ).order_by(MealTransaction.timestamp.desc()).limit(limit).all()


def update_meal_balance(session, user_id, amount, description=None):
    """Обновить баланс питания"""
    student = session.query(Student).filter_by(user_id=user_id).first()
    if not student:
        return None

    if not student.meal_account:
        meal_account = MealAccount(student_id=student.id, balance=0.0)
        session.add(meal_account)
        session.flush()
    else:
        meal_account = student.meal_account

    old_balance = meal_account.balance
    meal_account.balance += amount

    transaction_type = TransactionType.DEPOSIT if amount > 0 else TransactionType.WITHDRAWAL

    transaction = MealTransaction(
        account_id=meal_account.id,
        amount=abs(amount),
        transaction_type=transaction_type,
        description=description or ("Пополнение" if amount > 0 else "Списание"),
        timestamp=datetime.now()
    )
    session.add(transaction)

    session.commit()
    return meal_account.balance