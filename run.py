"""Запуск приложения"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QIcon
from client.ui.dialogs.login_dialog import LoginDialog


def get_main_window(user_data):
    """Создание главного окна в зависимости от роли пользователя"""
    from client.ui.pages import (
        AdminMainWindow, TeacherMainWindow, StudentMainWindow,
        ParentMainWindow, DeputyMainWindow, SecurityMainWindow,
        CashierMainWindow, LibrarianMainWindow, DirectorMainWindow,
    )

    user_id = user_data['user_id']
    current_role = user_data.get('role', 'student')
    available_roles = user_data.get('available_roles', [current_role])
    user_name = user_data.get('name', '')
    user_surname = user_data.get('surname', '')
    user_email = user_data.get('email', '')
    user_phone = user_data.get('phone', '')

    print(f"Пользователь: {user_data.get('login', 'unknown')}")
    print(f"   Текущая роль: {current_role}")
    print(f"   Доступные роли: {available_roles}")

    role_window_map = {
        "admin": AdminMainWindow,
        "teacher": TeacherMainWindow,
        "student": StudentMainWindow,
        "parent": ParentMainWindow,
        "deputy": DeputyMainWindow,
        "security": SecurityMainWindow,
        "cashier": CashierMainWindow,
        "librarian": LibrarianMainWindow,
        "director": DirectorMainWindow,
    }

    window_class = role_window_map.get(current_role)
    if window_class is None:
        from client.ui.base_window import BaseMainWindow
        window_class = BaseMainWindow

    return window_class(
        user_id=user_id,
        user_name=user_name,
        user_surname=user_surname,
        current_role=current_role,
        available_roles=available_roles,
        email=user_email,
        phone=user_phone
    )


class AppManager:
    def __init__(self):
        self.current_window = None
        self.login_dialog = None
        self.user_data = None
        self.is_switching = False

    def show_login(self):
        self.login_dialog = LoginDialog()
        if self.login_dialog.exec():
            self.user_data = self.login_dialog.get_user_data()
            self.show_main_window()
        else:
            sys.exit(0)

    def show_main_window(self, new_role=None):
        if self.is_switching:
            return
        self.is_switching = True

        if new_role:
            self.user_data['role'] = new_role
            print(f"AppManager: открываем окно для роли: {new_role}")

        try:
            new_window = get_main_window(self.user_data)
        except Exception as e:
            print(f"Ошибка создания окна: {e}")
            import traceback
            traceback.print_exc()
            self.is_switching = False
            return

        old_window = self.current_window
        self.current_window = new_window

        # Подключаем сигналы
        if hasattr(self.current_window, 'role_changed'):
            try:
                self.current_window.role_changed.disconnect()
            except:
                pass
            self.current_window.role_changed.connect(self.on_role_changed)

        if hasattr(self.current_window, 'logout_signal'):
            try:
                self.current_window.logout_signal.disconnect()
            except:
                pass
            self.current_window.logout_signal.connect(self.on_logout)

        self.current_window.show()
        self.current_window.raise_()
        self.current_window.activateWindow()

        if old_window:
            try:
                old_window.close()
                old_window.deleteLater()
            except:
                pass

        self.is_switching = False

    def on_role_changed(self, new_role):
        if self.is_switching:
            return
        print(f"AppManager: смена роли на {new_role}")
        QTimer.singleShot(50, lambda: self.show_main_window(new_role))

    def on_logout(self):
        if self.current_window:
            self.current_window.close()
        self.show_login()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("STUDY CORE")
    app.setStyle('Fusion')

    # Установка иконки приложения
    icon_paths = [
        Path("client/ui/resources/logo.ico"),
        Path("server/img/logo.ico"),
        Path("logo.ico"),
    ]

    for icon_path in icon_paths:
        if icon_path.exists():
            app.setWindowIcon(QIcon(str(icon_path)))
            print(f"Иконка приложения загружена: {icon_path}")
            break

    manager = AppManager()
    manager.show_login()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()