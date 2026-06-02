#!/usr/bin/env python
"""Запуск приложения"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from client.ui.dialogs.login_dialog import LoginDialog
from client.ui.base_window import BaseMainWindow
from client.ui.pages.teacher_pages import TeacherMainWindow
from client.ui.pages.deputy_pages import DeputyMainWindow
from client.ui.pages.security_pages import SecurityMainWindow
from client.ui.pages.cashier_pages import CashierMainWindow
from client.ui.pages.librarian_pages import LibrarianMainWindow
from client.ui.pages.admin_pages import AdminMainWindow
from client.ui.pages.student_pages import StudentMainWindow
from client.ui.pages.parent_pages import ParentMainWindow
from client.ui.pages.director_pages import DirectorMainWindow
from client.ui.pages.staff_pages import StaffMainWindow
from client.api_client import api_client


def get_user_roles_from_api(user_id: int):
    user = api_client.get_current_user()
    if user:
        return user.get("roles", ["student"])
    return ["student"]


def get_main_window(user_data):
    user_id = user_data['user_id']
    current_role = user_data.get('role', 'student')
    available_roles = get_user_roles_from_api(user_id)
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
        "staff": StaffMainWindow,
    }

    window_class = role_window_map.get(current_role, BaseMainWindow)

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

    manager = AppManager()
    manager.show_login()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()