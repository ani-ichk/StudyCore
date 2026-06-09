from server.models import User, UserRole, Role
from .security import PasswordHasher


def authenticate_user(db, login, password, role_name=None):
    """
    Аутентификация пользователя с проверкой пароля и роли

    Args:
        db: Сессия базы данных
        login: Логин пользователя
        password: Пароль
        role_name: Опциональное имя роли для проверки
    """
    if db is None:
        return None

    user = db.query(User).filter_by(login=login, is_active=True).first()

    if user and PasswordHasher.verify_password(password, user.password):
        if role_name is None:
            return user

        role = db.query(Role).filter_by(name=role_name).first()
        if role:
            user_role = db.query(UserRole).filter_by(
                user_id=user.id, role_id=role.id
            ).first()
            if user_role:
                return user

    return None


def authenticate_user_by_email(db, email, password):
    """Аутентификация по email"""
    if db is None:
        return None

    user = db.query(User).filter_by(email=email, is_active=True).first()

    if user and PasswordHasher.verify_password(password, user.password):
        return user
    return None


def change_password(db, user_id, old_password, new_password):
    """Смена пароля пользователя"""
    try:
        if db is None:
            return False, "Ошибка подключения к базе данных"

        user = db.query(User).get(user_id)
        if not user:
            return False, "Пользователь не найден"

        if not PasswordHasher.verify_password(old_password, user.password):
            return False, "Неверный текущий пароль"

        if not PasswordHasher.is_password_strong(new_password):
            return False, "Пароль слишком слабый. Используйте минимум 8 символов, заглавные и строчные буквы, цифры и спецсимволы"

        user.password = PasswordHasher.hash_password(new_password)
        db.commit()

        return True, "Пароль успешно изменен"
    except Exception as e:
        db.rollback()
        return False, f"Ошибка при смене пароля: {str(e)}"


def reset_password(db, user_id, new_password):
    """Сброс пароля (для администратора)"""
    try:
        if db is None:
            return False, "Ошибка подключения к базе данных"

        user = db.query(User).get(user_id)
        if not user:
            return False, "Пользователь не найден"

        user.password = PasswordHasher.hash_password(new_password)
        db.commit()

        return True, "Пароль успешно сброшен"
    except Exception as e:
        db.rollback()
        return False, f"Ошибка при сбросе пароля: {str(e)}"