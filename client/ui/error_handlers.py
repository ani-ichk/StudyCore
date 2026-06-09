"""Централизованная обработка ошибок для всего приложения"""

from typing import Optional, Dict
from PyQt6.QtWidgets import QMessageBox, QWidget


class ErrorHandler:
    """Централизованный обработчик ошибок с понятными сообщениями"""

    ERROR_MESSAGES: Dict[str, str] = {
        "Invalid credentials": "Неверный логин или пароль.\nПожалуйста, проверьте введенные данные.",
        "User not found": "Пользователь не найден.\nПроверьте правильность ввода.",
        "Account is disabled": "Учетная запись деактивирована.\nОбратитесь к администратору.",
        "Token expired": "Сессия истекла.\nПожалуйста, войдите заново.",
        "Password too weak": "Пароль слишком слабый.\nТребования: минимум 8 символов, заглавные и строчные буквы, цифры, специальные символы",
        "Password too short": "Пароль слишком короткий.\nМинимальная длина - 8 символов.",
        "Password mismatch": "Пароли не совпадают.\nПроверьте правильность ввода.",
        "Email invalid": "Неверный формат email.\nПример: user@example.com",
        "Student cannot have other roles": "Ученик не может иметь другие роли.\nТолько роль Ученик доступна.",
        "Admin cannot have other roles": "Администратор не может иметь другие роли.\nТолько роль Администратор доступна.",
        "User already exists": "Пользователь с таким логином уже существует.\nПожалуйста, выберите другой логин.",
        "Connection error": "Ошибка подключения к серверу.\nПроверьте: запущен ли сервер, правильность адреса, сетевое соединение",
        "Insufficient funds": "Недостаточно средств на балансе.\nПополните баланс для совершения операции.",
        "Schedule conflict": "Конфликт в расписании.\nУчитель уже занят в это время, класс уже занят, кабинет уже занят",
    }

    @classmethod
    def get_user_message(cls, error: Exception, context: str = "") -> str:
        """Получение понятного сообщения об ошибке по исключению"""
        error_str = str(error).lower()

        for key, message in cls.ERROR_MESSAGES.items():
            if key.lower() in error_str:
                return message

        if context:
            return f"Ошибка {context}: {str(error)}"
        return f"Ошибка: {str(error)}"

    @classmethod
    def show_error(cls, parent: Optional[QWidget], error: Exception, context: str = "", title: str = "Ошибка") -> None:
        """Отображение сообщения об ошибке в понятном виде"""
        message = cls.get_user_message(error, context)
        QMessageBox.critical(parent, title, message)

    @classmethod
    def show_warning(cls, parent: Optional[QWidget], message: str, title: str = "Предупреждение") -> None:
        """Отображение предупреждения"""
        QMessageBox.warning(parent, title, message)

    @classmethod
    def show_info(cls, parent: Optional[QWidget], message: str, title: str = "Информация") -> None:
        """Отображение информационного сообщения"""
        QMessageBox.information(parent, title, message)


class ValidationRules:
    """Правила валидации для различных полей"""

    @staticmethod
    def validate_login(login: str) -> tuple:
        """Проверка логина: не пустой, минимум 3 символа, начинается с буквы"""
        if not login:
            return False, "Логин не может быть пустым"
        if len(login) < 3:
            return False, "Логин должен содержать минимум 3 символа"
        if len(login) > 50:
            return False, "Логин не может быть длиннее 50 символов"
        if not login[0].isalpha():
            return False, "Логин должен начинаться с буквы"
        return True, ""

    @staticmethod
    def validate_password(password: str, confirm_password: str = None) -> tuple:
        """Проверка пароля: минимум 8 символов, наличие заглавных, строчных, цифр, спецсимволов"""
        if not password:
            return False, "Пароль не может быть пустым"
        if len(password) < 8:
            return False, "Пароль должен содержать минимум 8 символов"

        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in '!@#$%^&*()_+-=[]{};:,.?/' for c in password)

        if not has_upper:
            return False, "Пароль должен содержать хотя бы одну заглавную букву"
        if not has_lower:
            return False, "Пароль должен содержать хотя бы одну строчную букву"
        if not has_digit:
            return False, "Пароль должен содержать хотя бы одну цифру"
        if not has_special:
            return False, "Пароль должен содержать хотя бы один специальный символ"

        if confirm_password is not None and password != confirm_password:
            return False, "Пароли не совпадают"

        return True, ""

    @staticmethod
    def validate_email(email: str) -> tuple:
        """Проверка формата email (необязательное поле)"""
        if not email:
            return True, ""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Неверный формат email. Пример: user@example.com"
        return True, ""

    @staticmethod
    def validate_name(name: str, field_name: str = "Имя") -> tuple:
        """Проверка имени или фамилии: не пустое, минимум 2 символа, только буквы и дефис"""
        if not name:
            return False, f"{field_name} не может быть пустым"
        if len(name) < 2:
            return False, f"{field_name} должно содержать минимум 2 символа"
        if len(name) > 50:
            return False, f"{field_name} не может быть длиннее 50 символов"
        if not all(c.isalpha() or c in '- ' for c in name):
            return False, f"{field_name} может содержать только буквы, дефис и пробел"
        return True, ""

    @staticmethod
    def validate_amount(amount: float, min_amount: float = 10, max_amount: float = 10000) -> tuple:
        """Проверка суммы: положительная, в допустимых пределах"""
        if amount <= 0:
            return False, "Сумма должна быть положительной"
        if amount < min_amount:
            return False, f"Минимальная сумма: {min_amount} руб."
        if amount > max_amount:
            return False, f"Максимальная сумма: {max_amount} руб."
        return True, ""