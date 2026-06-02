"""Страницы для администратора"""
from typing import Dict

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QFrame, QScrollArea, QGroupBox, QComboBox,
    QLineEdit, QMessageBox, QTabWidget, QFormLayout, QCheckBox, QSpinBox,
    QDialog, QDialogButtonBox, QListWidget, QListWidgetItem, QFileDialog,
    QTextEdit, QGridLayout, QDateEdit, QApplication
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor, QPixmap
from datetime import datetime
import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow


class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление пользователя")
        self.setFixedSize(500, 650)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.login_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.surname_edit = QLineEdit()
        self.name_edit = QLineEdit()
        self.patronymic_edit = QLineEdit()
        self.email_edit = QLineEdit()
        self.phone_edit = QLineEdit()

        self.roles_list = QListWidget()
        self.roles_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.roles_list.setMaximumHeight(100)

        all_roles = ["admin", "teacher", "student", "parent", "deputy", "security", "cashier", "librarian", "staff"]
        role_display = {
            "admin": "Администратор",
            "teacher": "Учитель",
            "student": "Ученик",
            "parent": "Родитель",
            "deputy": "Завуч",
            "security": "Охранник",
            "cashier": "Кассир",
            "librarian": "Библиотекарь",
            "staff": "Персонал"
        }

        for role in all_roles:
            item = QListWidgetItem(role_display.get(role, role))
            item.setData(Qt.ItemDataRole.UserRole, role)
            self.roles_list.addItem(item)

        form_layout.addRow("Логин:", self.login_edit)
        form_layout.addRow("Пароль:", self.password_edit)
        form_layout.addRow("Фамилия:", self.surname_edit)
        form_layout.addRow("Имя:", self.name_edit)
        form_layout.addRow("Отчество:", self.patronymic_edit)
        form_layout.addRow("Email:", self.email_edit)
        form_layout.addRow("Телефон:", self.phone_edit)
        form_layout.addRow("Роли (можно выбрать несколько):", self.roles_list)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_user_data(self):
        selected_roles = []
        for i in range(self.roles_list.count()):
            item = self.roles_list.item(i)
            if item.isSelected():
                selected_roles.append(item.data(Qt.ItemDataRole.UserRole))
        return {
            'login': self.login_edit.text(),
            'password': self.password_edit.text(),
            'surname': self.surname_edit.text(),
            'name': self.name_edit.text(),
            'patronymic': self.patronymic_edit.text() or None,
            'email': self.email_edit.text() or None,
            'phone': self.phone_edit.text() or None,
            'role_names': selected_roles
        }


class EditUserDialog(QDialog):
    def __init__(self, user_data, parent=None):
        super().__init__(parent)
        self.user_data = user_data
        self.original_login = user_data.get("login", "")
        self.setWindowTitle(f"Редактирование пользователя - {self.original_login}")
        self.setFixedSize(500, 650)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        # Логин
        self.login_edit = QLineEdit()
        self.login_edit.setText(self.user_data.get("login", ""))
        self.login_edit.setPlaceholderText("Логин")
        form_layout.addRow("Логин:", self.login_edit)

        # Новый пароль (без старого пароля - для админа)
        self.new_password_edit = QLineEdit()
        self.new_password_edit.setPlaceholderText("Оставьте пустым, чтобы не менять")
        self.new_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("Новый пароль:", self.new_password_edit)

        # Подтверждение нового пароля
        self.confirm_password_edit = QLineEdit()
        self.confirm_password_edit.setPlaceholderText("Подтвердите новый пароль")
        self.confirm_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("Подтверждение:", self.confirm_password_edit)

        self.surname_edit = QLineEdit()
        self.surname_edit.setText(self.user_data.get("surname", ""))
        form_layout.addRow("Фамилия:", self.surname_edit)

        self.name_edit = QLineEdit()
        self.name_edit.setText(self.user_data.get("name", ""))
        form_layout.addRow("Имя:", self.name_edit)

        self.patronymic_edit = QLineEdit()
        self.patronymic_edit.setText(self.user_data.get("patronymic") or "")
        form_layout.addRow("Отчество:", self.patronymic_edit)

        self.email_edit = QLineEdit()
        self.email_edit.setText(self.user_data.get("email") or "")
        form_layout.addRow("Email:", self.email_edit)

        self.phone_edit = QLineEdit()
        self.phone_edit.setText(self.user_data.get("phone") or "")
        form_layout.addRow("Телефон:", self.phone_edit)

        self.is_active_check = QCheckBox("Активен")
        self.is_active_check.setChecked(self.user_data.get("is_active", True))
        form_layout.addRow("Статус:", self.is_active_check)

        self.roles_list = QListWidget()
        self.roles_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.roles_list.setMaximumHeight(100)

        all_roles = ["admin", "teacher", "student", "parent", "deputy", "security", "cashier", "librarian", "staff"]
        role_display = {
            "admin": "Администратор",
            "teacher": "Учитель",
            "student": "Ученик",
            "parent": "Родитель",
            "deputy": "Завуч",
            "security": "Охранник",
            "cashier": "Кассир",
            "librarian": "Библиотекарь",
            "staff": "Персонал"
        }

        current_roles = self.user_data.get("roles", [])
        for role in all_roles:
            item = QListWidgetItem(role_display.get(role, role))
            item.setData(Qt.ItemDataRole.UserRole, role)
            if role in current_roles:
                item.setSelected(True)
            self.roles_list.addItem(item)

        form_layout.addRow("Роли:", self.roles_list)

        layout.addWidget(form_widget)

        info_label = QLabel("Для смены пароля введите новый пароль (мин. 8 символов)")
        info_label.setStyleSheet("color: #6C7A8A; font-size: 11px;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        self.error_label = QLabel()
        self.error_label.setStyleSheet("color: #DC3545; font-size: 11px;")
        self.error_label.setVisible(False)
        layout.addWidget(self.error_label)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def on_accept(self):
        """Проверка перед сохранением"""
        new_login = self.login_edit.text().strip()
        new_password = self.new_password_edit.text().strip()
        confirm_password = self.confirm_password_edit.text().strip()

        # Проверка на пустой логин
        if not new_login:
            self.error_label.setText("Логин не может быть пустым!")
            self.error_label.setVisible(True)
            return

        # Проверка уникальности логина (если изменился)
        if new_login != self.original_login:
            existing_users = api_client.get_users()
            for user in existing_users:
                if user.get("login") == new_login and user.get("id") != self.user_data.get("id"):
                    self.error_label.setText(f"Пользователь с логином '{new_login}' уже существует!")
                    self.error_label.setVisible(True)
                    return

        # Проверка пароля (если заполнен)
        if new_password or confirm_password:
            if not new_password:
                self.error_label.setText("Введите новый пароль!")
                self.error_label.setVisible(True)
                return
            if new_password != confirm_password:
                self.error_label.setText("Новый пароль и подтверждение не совпадают!")
                self.error_label.setVisible(True)
                return
            if len(new_password) < 8:
                self.error_label.setText("Новый пароль должен содержать минимум 8 символов!")
                self.error_label.setVisible(True)
                return

        self.accept()

    def get_user_data(self):
        selected_roles = []
        for i in range(self.roles_list.count()):
            item = self.roles_list.item(i)
            if item.isSelected():
                selected_roles.append(item.data(Qt.ItemDataRole.UserRole))

        data = {
            "login": self.login_edit.text().strip(),
            "surname": self.surname_edit.text(),
            "name": self.name_edit.text(),
            "patronymic": self.patronymic_edit.text() or None,
            "email": self.email_edit.text() or None,
            "phone": self.phone_edit.text() or None,
            "is_active": self.is_active_check.isChecked(),
            "role_names": selected_roles
        }

        # Если введен новый пароль, добавляем его
        if self.new_password_edit.text().strip():
            data["password"] = self.new_password_edit.text().strip()

        return data


class AdminPages:
    def __init__(self, user_id: int):
        self.user_id = user_id
        self.parent_window = None
        self.all_users = []
        self.users_table = None
        self.search_input = None
        self.keys_table = None
        self.logs_table = None

    # ==================== 1. ГЛАВНАЯ ====================
    def dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)

        title = QLabel("Главная")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        # Статистика
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)

        users = api_client.get_users()
        total_users = len(users)
        active_users = len([u for u in users if u.get('is_active', True)])
        books = api_client.get_books()
        keys = api_client.get_keys()

        stats_data = [
            ("Пользователей", f"{total_users}"),
            ("Активных", str(active_users)),
            ("Книг в библиотеке", str(len(books))),
            ("Ключей", str(len(keys))),
        ]

        for label, value in stats_data:
            card = self._create_stat_card(label, value)
            stats_layout.addWidget(card)

        layout.addLayout(stats_layout)

        # Таблица последних пользователей
        activity_title = QLabel("ПОСЛЕДНИЕ ПОЛЬЗОВАТЕЛИ")
        activity_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 20px;")
        layout.addWidget(activity_title)

        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["ID", "Логин", "ФИО", "Email", "Роли"])
        table.setStyleSheet(self._table_style())
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        users_to_show = users[:10] if len(users) > 10 else users
        table.setRowCount(len(users_to_show))
        for i, user in enumerate(users_to_show):
            table.setItem(i, 0, QTableWidgetItem(str(user.get("id", ""))))
            table.setItem(i, 1, QTableWidgetItem(user.get("login", "")))
            name = f"{user.get('surname', '')} {user.get('name', '')}"
            table.setItem(i, 2, QTableWidgetItem(name))
            table.setItem(i, 3, QTableWidgetItem(user.get("email", "-")))
            roles_str = ", ".join(user.get("roles", []))
            table.setItem(i, 4, QTableWidgetItem(roles_str))

        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setMinimumHeight(250)
        layout.addWidget(table)

        layout.addStretch()
        return page

    def refresh_dashboard(self):
        """Обновить главную страницу"""
        # Просто пересоздаём страницу
        if 0 in self.pages:
            new_page = self.dashboard_page()
            old_page = self.pages[0]

            # Заменяем страницу
            index = self.content_stack.indexOf(old_page)
            if index != -1:
                self.content_stack.removeWidget(old_page)
                old_page.deleteLater()
                self.content_stack.insertWidget(index, new_page)
                self.pages[0] = new_page

                # Если сейчас показывали старую страницу, показываем новую
                if self.content_stack.currentWidget() == old_page:
                    self.content_stack.setCurrentWidget(new_page)

    def _create_stat_card(self, label, value):
        card = QFrame()
        card.setFixedHeight(100)
        card.setMinimumWidth(160)
        card.setStyleSheet("background-color: #66001F; border-radius: 16px;")
        layout = QVBoxLayout(card)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(5)
        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #FFFFFF;")
        label_label = QLabel(label)
        label_label.setStyleSheet("font-size: 12px; color: #FFFFFF;")
        layout.addWidget(value_label)
        layout.addWidget(label_label)
        return card

    # ==================== 2. ПОЛЬЗОВАТЕЛИ ====================
    def users_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Управление пользователями")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        # Панель поиска
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по логину или ФИО...")
        self.search_input.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
        self.search_input.textChanged.connect(self.filter_users)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        # Кнопки действий
        actions_layout = QHBoxLayout()

        add_btn = QPushButton("Добавить пользователя")
        add_btn.setFixedSize(180, 35)
        add_btn.setStyleSheet("background-color: #28A745; color: white; border-radius: 8px;")
        add_btn.clicked.connect(self.add_user)
        actions_layout.addWidget(add_btn)

        edit_btn = QPushButton("Редактировать")
        edit_btn.setFixedSize(150, 35)
        edit_btn.setStyleSheet("background-color: #114F99; color: white; border-radius: 8px;")
        edit_btn.clicked.connect(self.edit_selected_user)
        actions_layout.addWidget(edit_btn)

        delete_btn = QPushButton("Удалить")
        delete_btn.setFixedSize(120, 35)
        delete_btn.setStyleSheet("background-color: #DC3545; color: white; border-radius: 8px;")
        delete_btn.clicked.connect(self.delete_selected_user)
        actions_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(120, 35)
        refresh_btn.setStyleSheet("background-color: #6C7A8A; color: white; border-radius: 8px;")
        refresh_btn.clicked.connect(self.load_users_table)
        actions_layout.addWidget(refresh_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        # Таблица пользователей
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(7)
        self.users_table.setHorizontalHeaderLabels(["ID", "Логин", "Фамилия", "Имя", "Email", "Роли", "Статус"])
        self.users_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.users_table.setStyleSheet(self._table_style())
        self.users_table.setMinimumHeight(400)

        # Настройка ширины столбцов
        self.users_table.setColumnWidth(0, 50)
        self.users_table.setColumnWidth(1, 120)
        self.users_table.setColumnWidth(2, 120)
        self.users_table.setColumnWidth(3, 120)
        self.users_table.setColumnWidth(4, 180)
        self.users_table.setColumnWidth(5, 200)
        self.users_table.horizontalHeader().setStretchLastSection(True)

        layout.addWidget(self.users_table)

        self.load_users_table()
        layout.addStretch()
        return page

    def load_users_table(self):
        """Загрузка таблицы пользователей через API"""
        try:
            print("Загрузка пользователей...")
            users = api_client.get_users()
            print(f"Загружено пользователей: {len(users)}")
            self.all_users = users
            self._update_user_table(users)
        except Exception as e:
            print(f"Ошибка загрузки пользователей: {e}")
            QMessageBox.warning(self.parent_window, "Ошибка", f"Не удалось загрузить пользователей: {str(e)}")

    def _update_user_table(self, users):
        # Сохраняем текущие ширины столбцов
        column_widths = []
        for col in range(self.users_table.columnCount()):
            column_widths.append(self.users_table.columnWidth(col))

        self.users_table.setRowCount(len(users))
        for i, user in enumerate(users):
            self.users_table.setItem(i, 0, QTableWidgetItem(str(user.get("id", ""))))
            self.users_table.setItem(i, 1, QTableWidgetItem(user.get("login", "")))
            self.users_table.setItem(i, 2, QTableWidgetItem(user.get("surname", "")))
            self.users_table.setItem(i, 3, QTableWidgetItem(user.get("name", "")))
            self.users_table.setItem(i, 4, QTableWidgetItem(user.get("email", "-")))
            roles_str = ", ".join(user.get("roles", []))
            self.users_table.setItem(i, 5, QTableWidgetItem(roles_str))

            is_active = user.get("is_active", True)
            status_text = "Активен" if is_active else "Неактивен"
            status_item = QTableWidgetItem(status_text)
            status_item.setForeground(QColor("#28A745") if is_active else QColor("#DC3545"))
            self.users_table.setItem(i, 6, status_item)

        # Восстанавливаем ширины столбцов
        for col, width in enumerate(column_widths):
            if width > 0:
                self.users_table.setColumnWidth(col, width)

        self.users_table.horizontalHeader().setStretchLastSection(True)

    def filter_users(self):
        search_text = self.search_input.text().strip().lower()
        if not search_text:
            self._update_user_table(self.all_users)
            return
        filtered = []
        for user in self.all_users:
            login = user.get("login", "").lower()
            surname = user.get("surname", "").lower()
            name = user.get("name", "").lower()
            if search_text in login or search_text in surname or search_text in name:
                filtered.append(user)
        self._update_user_table(filtered)

    def add_user(self):
        """Добавление пользователя"""
        dialog = AddUserDialog(self.parent_window)
        if dialog.exec():
            data = dialog.get_user_data()

            if not data['login'] or not data['password'] or not data['surname'] or not data['name']:
                QMessageBox.warning(self.parent_window, "Ошибка", "Заполните все обязательные поля!")
                return

            if not data['role_names']:
                QMessageBox.warning(self.parent_window, "Ошибка", "Выберите хотя бы одну роль!")
                return

            # Проверка уникальности логина
            existing_users = api_client.get_users()
            for user in existing_users:
                if user.get("login") == data['login']:
                    QMessageBox.warning(self.parent_window, "Ошибка",
                                        f"Пользователь с логином '{data['login']}' уже существует!")
                    return

            # Проверка email
            if data.get('email'):
                import re
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if not re.match(email_pattern, data['email']):
                    QMessageBox.warning(self.parent_window, "Ошибка",
                                        "Неверный формат email!\n\nПример правильного email: user@example.com")
                    return

            user_data = {
                "login": data['login'],
                "password": data['password'],
                "surname": data['surname'],
                "name": data['name'],
                "patronymic": data.get('patronymic'),
                "email": data.get('email'),
                "phone": data.get('phone'),
                "role_names": data['role_names']
            }

            try:
                print(f"Отправляем данные: {user_data}")
                result = api_client.create_user(user_data)
                print(f"Результат: {result}")

                if result:
                    QMessageBox.information(self.parent_window, "Успех", f"Пользователь {data['login']} добавлен!")
                    self.load_users_table()
                    # Обновляем главную страницу
                    if hasattr(self.parent_window, 'refresh_dashboard'):
                        self.parent_window.refresh_dashboard()
                else:
                    QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось добавить пользователя")
            except Exception as e:
                error_msg = str(e)
                print(f"Ошибка: {error_msg}")

                if "email" in error_msg.lower():
                    QMessageBox.warning(self.parent_window, "Ошибка",
                                        f"Ошибка валидации email:\n{error_msg}\n\nПример правильного email: user@example.com")
                elif "пароль" in error_msg.lower() or "password" in error_msg.lower() or "weak" in error_msg.lower():
                    QMessageBox.warning(self.parent_window, "Ошибка",
                                        "Пароль слишком слабый!\n\nТребования к паролю:\n- Минимум 8 символов\n- Заглавные буквы (A-Z)\n- Строчные буквы (a-z)\n- Цифры (0-9)\n- Спецсимволы (!@#$%^&*)")
                elif "логин" in error_msg.lower() or "login" in error_msg.lower():
                    QMessageBox.warning(self.parent_window, "Ошибка",
                                        f"Ошибка валидации логина:\n{error_msg}\n\nЛогин должен содержать минимум 3 символа и только буквы, цифры и подчеркивание")
                else:
                    QMessageBox.warning(self.parent_window, "Ошибка", f"Ошибка: {error_msg}")

    def edit_selected_user(self):
        selected = self.users_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self.parent_window, "Ошибка", "Выберите пользователя для редактирования!")
            return

        user_id = int(self.users_table.item(selected, 0).text())
        user_login = self.users_table.item(selected, 1).text()

        if user_login == "admin":
            QMessageBox.warning(self.parent_window, "Ошибка", "Нельзя редактировать администратора!")
            return

        user = api_client.get_user(user_id)
        if not user:
            QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось получить данные пользователя!")
            return

        dialog = EditUserDialog(user, self.parent_window)
        if dialog.exec():
            user_data = dialog.get_user_data()
            try:
                result = api_client.update_user(user_id, user_data)
                if result:
                    QMessageBox.information(self.parent_window, "Успех", f"Пользователь {user_login} обновлен!")
                    self.load_users_table()
                else:
                    QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось обновить пользователя")
            except Exception as e:
                error_msg = str(e)
                if "400" in error_msg or "weak" in error_msg.lower():
                    QMessageBox.warning(self.parent_window, "Ошибка",
                                        "Пароль слишком слабый!\n\nТребования к паролю:\n- Минимум 8 символов\n- Заглавные буквы (A-Z)\n- Строчные буквы (a-z)\n- Цифры (0-9)\n- Спецсимволы (!@#$%^&*)")
                else:
                    QMessageBox.warning(self.parent_window, "Ошибка", f"Ошибка: {error_msg}")

    def delete_selected_user(self):
        selected = self.users_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self.parent_window, "Ошибка", "Выберите пользователя для удаления!")
            return

        user_id = int(self.users_table.item(selected, 0).text())
        user_login = self.users_table.item(selected, 1).text()

        if user_login == "admin":
            QMessageBox.warning(self.parent_window, "Ошибка", "Нельзя удалить администратора!")
            return

        reply = QMessageBox.question(
            self.parent_window, "Подтверждение",
            f"Вы уверены, что хотите удалить пользователя '{user_login}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            if api_client.delete_user(user_id):
                QMessageBox.information(self.parent_window, "Успех", f"Пользователь {user_login} удален!")
                self.load_users_table()
            else:
                QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось удалить пользователя")

    # ==================== 3. ПРОПУСКНАЯ СИСТЕМА ====================
    def attendance_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Пропускная система")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        # QR-код
        qr_group = QGroupBox("Мой QR-код для входа/выхода")
        qr_group.setStyleSheet(self._group_style())
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        generate_btn = QPushButton("Сгенерировать QR-код")
        generate_btn.setFixedSize(250, 45)
        generate_btn.setStyleSheet(self._button_style_success())
        generate_btn.clicked.connect(self.generate_qr)
        qr_layout.addWidget(generate_btn)

        self.qr_preview_label = QLabel()
        self.qr_preview_label.setFixedSize(250, 250)
        self.qr_preview_label.setStyleSheet("border: 2px solid #E5E9F0; border-radius: 12px; background-color: #F8F9FA;")
        self.qr_preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_preview_label.setText("QR-код будет здесь\n\nНажмите кнопку для генерации")
        qr_layout.addWidget(self.qr_preview_label)

        info_label = QLabel("QR-код действителен 10 минут. Покажите его охраннику для прохода в школу.")
        info_label.setStyleSheet("font-size: 12px; color: #6C7A8A; margin-top: 10px;")
        qr_layout.addWidget(info_label)

        layout.addWidget(qr_group)

        # Статистика
        stats_group = QGroupBox("Статистика")
        stats_group.setStyleSheet(self._group_style())
        stats_layout = QVBoxLayout(stats_group)
        self.stats_label = QLabel("Загрузка статистики...")
        stats_layout.addWidget(self.stats_label)
        layout.addWidget(stats_group)

        layout.addStretch()
        return page

    def generate_qr(self):
        try:
            self.qr_preview_label.setText("Генерация QR-кода...")
            self.qr_preview_label.setStyleSheet("border: 2px solid #E5E9F0; border-radius: 12px; background-color: #F8F9FA; font-size: 14px;")
            QApplication.processEvents()

            qr_result = api_client.generate_qr("attendance")

            if qr_result and qr_result.get("image_base64"):
                qr_data = base64.b64decode(qr_result['image_base64'])
                pixmap = QPixmap()
                pixmap.loadFromData(qr_data)
                scaled_pixmap = pixmap.scaled(230, 230, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.qr_preview_label.setPixmap(scaled_pixmap)
                self.qr_preview_label.setStyleSheet("border: 2px solid #28A745; border-radius: 12px; background-color: white;")

                expires_at = qr_result.get('expires_at', '')
                if expires_at:
                    try:
                        exp_date = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
                        time_str = exp_date.strftime("%H:%M:%S")
                        QMessageBox.information(self.parent_window, "Успех", f"QR-код сгенерирован!\n\nДействителен до: {time_str}")
                    except:
                        QMessageBox.information(self.parent_window, "Успех", "QR-код сгенерирован!")
                else:
                    QMessageBox.information(self.parent_window, "Успех", "QR-код сгенерирован!")
            else:
                self.qr_preview_label.setText("❌ Ошибка генерации QR-кода")
                self.qr_preview_label.setStyleSheet("border: 2px solid #DC3545; border-radius: 12px; background-color: #F8F9FA; font-size: 14px;")
                QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            print(f"Ошибка генерации QR: {e}")
            self.qr_preview_label.setText("❌ Ошибка генерации QR-кода")
            self.qr_preview_label.setStyleSheet("border: 2px solid #DC3545; border-radius: 12px; background-color: #F8F9FA; font-size: 14px;")
            QMessageBox.critical(self.parent_window, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 4. КЛЮЧНИЦА ====================
    def keys_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Ключница")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        actions_layout = QHBoxLayout()

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(120, 35)
        refresh_btn.setStyleSheet(self._button_style_outline())
        refresh_btn.clicked.connect(self.load_all_keys_data)
        actions_layout.addWidget(refresh_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        # Таблица ключей
        keys_group = QGroupBox("Список ключей")
        keys_group.setStyleSheet(self._group_style())
        keys_layout = QVBoxLayout(keys_group)

        self.keys_table = QTableWidget()
        self.keys_table.setColumnCount(5)
        self.keys_table.setHorizontalHeaderLabels(["ID", "Номер", "Помещение", "Статус", "Кто взял"])
        self.keys_table.setStyleSheet(self._table_style())
        self.keys_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.keys_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.keys_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.keys_table.setMinimumHeight(200)
        keys_layout.addWidget(self.keys_table)
        layout.addWidget(keys_group)

        logs_group = QGroupBox("Журнал операций с ключами")
        logs_group.setStyleSheet(self._group_style())
        logs_layout = QVBoxLayout(logs_group)

        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(6)
        self.logs_table.setHorizontalHeaderLabels(
            ["Дата и время", "Ключ", "Помещение", "Операция", "Пользователь", "Кто выдал/принял"])
        self.logs_table.setStyleSheet(self._table_style())
        self.logs_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.logs_table.setMinimumHeight(250)
        logs_layout.addWidget(self.logs_table)
        layout.addWidget(logs_group)

        self.load_all_keys_data()
        layout.addStretch()
        return page

    def load_all_keys_data(self):
        """Загрузка всех данных о ключах"""
        self.load_keys_table()
        self.load_keys_logs()

    def load_keys_table(self):
        """Загрузка таблицы ключей"""
        keys = api_client.get_keys()
        self.keys_table.setRowCount(len(keys))
        for i, key in enumerate(keys):
            self.keys_table.setItem(i, 0, QTableWidgetItem(str(key.get("id", ""))))
            self.keys_table.setItem(i, 1, QTableWidgetItem(key.get("number", "")))
            self.keys_table.setItem(i, 2, QTableWidgetItem(key.get("room_number", "")))

            status = key.get("status", "available")
            if status == "available":
                status_text = "🟢 В наличии"
                status_color = QColor("#28A745")
                taken_by = "-"
            elif status == "issued":
                status_text = "🔴 Выдан"
                status_color = QColor("#DC3545")
                # Получаем информацию о том, кто взял
                logs = api_client.get_key_history(key.get("id"))
                taken_by = "-"
                for log in logs:
                    if log.get("returned_at") is None:
                        taken_by = log.get("user_name", "-")
                        break
            else:
                status_text = "⚠️ На обслуживании"
                status_color = QColor("#FFA500")
                taken_by = "-"

            status_item = QTableWidgetItem(status_text)
            status_item.setForeground(status_color)
            self.keys_table.setItem(i, 3, status_item)
            self.keys_table.setItem(i, 4, QTableWidgetItem(taken_by))

    def load_keys_logs(self):
        """Загрузка журнала операций с ключами"""
        keys = api_client.get_keys()
        all_logs = []

        for key in keys:
            logs = api_client.get_key_history(key.get("id"))
            for log in logs:
                all_logs.append({
                    "key_id": key.get("id"),
                    "key_number": key.get("number"),
                    "room": key.get("room_number", ""),
                    "action": log.get("action_type", ""),
                    "user_name": log.get("user_name", ""),
                    "created_at": log.get("created_at", ""),
                    "description": log.get("description", "")
                })

        # Сортируем по дате
        all_logs.sort(key=lambda x: x.get("created_at", ""), reverse=True)

        self.logs_table.setRowCount(len(all_logs))
        for i, log in enumerate(all_logs):
            # Дата и время
            created_at = log.get("created_at", "")
            try:
                dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                date_str = dt.strftime("%d.%m.%Y %H:%M:%S")
            except:
                date_str = created_at

            self.logs_table.setItem(i, 0, QTableWidgetItem(date_str))
            self.logs_table.setItem(i, 1, QTableWidgetItem(log.get("key_number", "")))
            self.logs_table.setItem(i, 2, QTableWidgetItem(log.get("room", "")))

            action = log.get("action", "")
            if action == "issue":
                action_text = "Выдача"
                action_color = QColor("#28A745")
            elif action == "return":
                action_text = "Возврат"
                action_color = QColor("#114F99")
            elif action == "report_lost":
                action_text = "⚠Потеря"
                action_color = QColor("#DC3545")
            elif "maintenance" in action:
                action_text = "Обслуживание"
                action_color = QColor("#FFA500")
            else:
                action_text = action
                action_color = QColor("#6C7A8A")

            action_item = QTableWidgetItem(action_text)
            action_item.setForeground(action_color)
            self.logs_table.setItem(i, 3, action_item)
            self.logs_table.setItem(i, 4, QTableWidgetItem(log.get("user_name", "-")))
            self.logs_table.setItem(i, 5, QTableWidgetItem(log.get("description", "-")))

    def issue_key_dialog(self):
        """Диалог выдачи ключа"""
        all_keys = api_client.get_keys()
        available_keys = [k for k in all_keys if k.get("status") == "available"]

        if not available_keys:
            QMessageBox.warning(self.parent_window, "Ошибка", "Нет доступных ключей для выдачи!")
            return

        dialog = QDialog(self.parent_window)
        dialog.setWindowTitle("Выдача ключа")
        dialog.setFixedSize(400, 350)
        layout = QVBoxLayout(dialog)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)

        # Выбор ключа
        key_combo = QComboBox()
        for key in available_keys:
            key_combo.addItem(f"{key.get('number')} - {key.get('room_number', '')}", key.get("id"))
        form_layout.addRow("Ключ:", key_combo)

        # Пользователь
        user_input = QLineEdit()
        user_input.setPlaceholderText("Введите ID или логин пользователя")
        form_layout.addRow("Пользователь:", user_input)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec():
            key_id = key_combo.currentData()
            user_text = user_input.text().strip()

            if not user_text:
                QMessageBox.warning(self.parent_window, "Ошибка", "Введите пользователя!")
                return

            # Находим пользователя
            users = api_client.get_users()
            target_user = None
            for user in users:
                if str(user.get("id")) == user_text or user.get("login") == user_text:
                    target_user = user
                    break

            if not target_user:
                QMessageBox.warning(self.parent_window, "Ошибка", f"Пользователь '{user_text}' не найден!")
                return

            if api_client.issue_key(key_id):
                QMessageBox.information(self.parent_window, "Успех",
                    f"Ключ выдан пользователю {target_user.get('surname')} {target_user.get('name')}")
                self.load_all_keys_data()
            else:
                QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось выдать ключ")

    def return_key_dialog(self):
        """Диалог возврата ключа"""
        all_keys = api_client.get_keys()
        issued_keys = [k for k in all_keys if k.get("status") == "issued"]

        if not issued_keys:
            QMessageBox.warning(self.parent_window, "Ошибка", "Нет выданных ключей для возврата!")
            return

        dialog = QDialog(self.parent_window)
        dialog.setWindowTitle("Возврат ключа")
        dialog.setFixedSize(400, 350)
        layout = QVBoxLayout(dialog)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)

        # Выбор ключа
        key_combo = QComboBox()
        for key in issued_keys:
            # Получаем информацию о том, кто взял
            logs = api_client.get_key_history(key.get("id"))
            taken_by = "-"
            for log in logs:
                if log.get("action_type") == "issue" and log.get("returned_at") is None:
                    taken_by = log.get("user_name", "-")
                    break
            key_combo.addItem(f"{key.get('number')} - {key.get('room_number', '')} (взял: {taken_by})", key.get("id"))
        form_layout.addRow("Ключ:", key_combo)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec():
            key_id = key_combo.currentData()
            if api_client.return_key(key_id):
                QMessageBox.information(self.parent_window, "Успех", "Ключ возвращен!")
                self.load_all_keys_data()
            else:
                QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось вернуть ключ")

    # ==================== 5. КОШЕЛЕК ====================
    def wallet_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Кошелек / Питание")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        # Баланс
        balance_group = QGroupBox("Мой баланс")
        balance_group.setStyleSheet(self._group_style())
        balance_layout = QVBoxLayout(balance_group)

        # Баланс - только цифра
        self.balance_label = QLabel()
        self.balance_label.setStyleSheet("font-size: 32px; font-weight: bold; color: #28A745; padding: 15px;")
        self.balance_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        balance_layout.addWidget(self.balance_label)

        # Кнопка пополнения - справа
        topup_layout = QHBoxLayout()
        topup_layout.addStretch()
        topup_btn = QPushButton("Пополнить баланс")
        topup_btn.setFixedSize(150, 35)
        topup_btn.setStyleSheet(self._button_style_success())
        topup_btn.clicked.connect(self.topup_balance)
        topup_layout.addWidget(topup_btn)
        balance_layout.addLayout(topup_layout)

        layout.addWidget(balance_group)

        # Быстрые операции (оплата по талону)
        quick_group = QGroupBox("Быстрая оплата по талону")
        quick_group.setStyleSheet(self._group_style())
        quick_layout = QHBoxLayout(quick_group)

        quick_prices = [
            ("Завтрак\n85 ₽", 85),
            ("Обед\n120 ₽", 120),
            ("Полдник\n75 ₽", 75),
            ("Комплекс\n200 ₽", 200),
        ]

        for text, amount in quick_prices:
            btn = QPushButton(text)
            btn.setFixedSize(100, 70)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #F8F9FA;
                    border: 1px solid #E5E9F0;
                    border-radius: 8px;
                    font-size: 12px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #E8F0FE;
                    border-color: #114F99;
                }
            """)
            btn.clicked.connect(lambda checked, a=amount: self.quick_pay_by_ticket(a))
            quick_layout.addWidget(btn)

        quick_layout.addStretch()
        layout.addWidget(quick_group)

        # Меню на сегодня
        menu_group = QGroupBox("Меню на сегодня")
        menu_group.setStyleSheet(self._group_style())
        menu_layout = QVBoxLayout(menu_group)
        self.menu_label = QLabel("Загрузка меню...")
        self.menu_label.setStyleSheet("font-size: 13px; padding: 10px;")
        self.menu_label.setWordWrap(True)
        menu_layout.addWidget(self.menu_label)
        layout.addWidget(menu_group)

        # История операций
        history_title = QLabel("История операций")
        history_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(history_title)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Дата", "Тип", "Сумма", "Назначение"])
        self.history_table.setStyleSheet(self._table_style())
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.history_table.setMinimumHeight(200)
        layout.addWidget(self.history_table)

        self.load_wallet_data()
        layout.addStretch()
        return page

    def load_wallet_data(self):
        """Загрузка всех данных кошелька"""
        try:
            # Загружаем баланс
            balance = api_client.get_meal_balance(self.user_id)
            self.balance_label.setText(f"{balance:.2f} руб.")
            print(f"Баланс загружен: {balance:.2f} руб.")

            # Загружаем историю транзакций
            transactions = api_client.get_meal_transactions(self.user_id)
            self.history_table.setRowCount(len(transactions))

            for i, trans in enumerate(transactions):
                date_str = trans.get("timestamp", "")
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    pass

                self.history_table.setItem(i, 0, QTableWidgetItem(date_str))

                trans_type = trans.get("transaction_type", "")
                if trans_type == "DEPOSIT":
                    type_text = "Пополнение"
                    type_color = QColor("#28A745")
                else:
                    type_text = "Списание"
                    type_color = QColor("#DC3545")

                type_item = QTableWidgetItem(type_text)
                type_item.setForeground(type_color)
                self.history_table.setItem(i, 1, type_item)

                amount = trans.get("amount", 0)
                if trans_type == "DEPOSIT":
                    amount_text = f"+{amount:.2f} руб."
                    amount_color = QColor("#28A745")
                else:
                    amount_text = f"-{amount:.2f} руб."
                    amount_color = QColor("#DC3545")

                amount_item = QTableWidgetItem(amount_text)
                amount_item.setForeground(amount_color)
                self.history_table.setItem(i, 2, amount_item)
                self.history_table.setItem(i, 3, QTableWidgetItem(trans.get("description", "-")))

            # Загружаем меню
            menu = api_client.get_today_menu()
            if menu:
                menu_text = f"Завтрак: {menu.get('breakfast', 'Не указано')}\n\n"
                menu_text += f"Обед: {menu.get('lunch', 'Не указано')}\n\n"
                menu_text += f"Полдник: {menu.get('snack', 'Не указано')}"
                self.menu_label.setText(menu_text)
            else:
                self.menu_label.setText("Меню на сегодня не загружено")

        except Exception as e:
            print(f"Ошибка загрузки данных кошелька: {e}")
            self.balance_label.setText("0.00 руб.")
            self.menu_label.setText("Ошибка загрузки меню")

    def get_today_menu(self) -> Dict:
        """Получение меню на сегодня"""
        return {
            "breakfast": "Каша рисовая с маслом, чай, булочка",
            "lunch": "Салат овощной, борщ, котлета с пюре, компот",
            "snack": "Йогурт, яблоко, печенье"
        }

    def topup_balance(self):
        """Пополнение баланса"""
        dialog = QDialog(self.parent_window)
        dialog.setWindowTitle("Пополнение баланса")
        dialog.setFixedSize(450, 400)
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)

        amount_layout = QHBoxLayout()
        amount_layout.addWidget(QLabel("Сумма пополнения:"))
        amount_spin = QSpinBox()
        amount_spin.setRange(10, 10000)
        amount_spin.setValue(100)
        amount_spin.setSuffix(" руб.")
        amount_layout.addWidget(amount_spin)
        layout.addLayout(amount_layout)

        layout.addWidget(QLabel("Способ оплаты:"))
        payment_method = QComboBox()
        payment_method.addItems([
            "Банковская карта",
            "СБП",
            "Наличные",
            "Банковский перевод"
        ])
        layout.addWidget(payment_method)

        layout.addWidget(QLabel("Комментарий:"))
        comment_edit = QLineEdit()
        comment_edit.setPlaceholderText("Например: Пополнение на обед")
        layout.addWidget(comment_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec():
            amount = amount_spin.value()
            method = payment_method.currentText()
            comment = comment_edit.text().strip()

            description = f"Пополнение через {method}"
            if comment:
                description += f" ({comment})"

            try:
                success = api_client.topup_meal(self.user_id, amount, description)

                if success:
                    # Просто обновляем баланс
                    new_balance = api_client.get_meal_balance(self.user_id)
                    self.balance_label.setText(f"{new_balance:.2f} руб.")
                    # Обновляем историю
                    self.load_meal_transactions()
                    QMessageBox.information(self.parent_window, "Успех",
                                            f"Баланс пополнен на {amount} руб.")
                else:
                    QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось пополнить баланс")
            except Exception as e:
                QMessageBox.critical(self.parent_window, "Ошибка", f"Ошибка: {str(e)}")

    def load_meal_transactions(self):
        """Обновление только истории транзакций"""
        try:
            transactions = api_client.get_meal_transactions(self.user_id)
            self.history_table.setRowCount(len(transactions))

            for i, trans in enumerate(transactions):
                date_str = trans.get("timestamp", "")
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    pass

                self.history_table.setItem(i, 0, QTableWidgetItem(date_str))

                trans_type = trans.get("transaction_type", "")
                if trans_type == "DEPOSIT":
                    type_text = "Пополнение"
                    type_color = QColor("#28A745")
                else:
                    type_text = "Списание"
                    type_color = QColor("#DC3545")

                type_item = QTableWidgetItem(type_text)
                type_item.setForeground(type_color)
                self.history_table.setItem(i, 1, type_item)

                amount = trans.get("amount", 0)
                if trans_type == "DEPOSIT":
                    amount_text = f"+{amount:.2f} руб."
                    amount_color = QColor("#28A745")
                else:
                    amount_text = f"-{amount:.2f} руб."
                    amount_color = QColor("#DC3545")

                amount_item = QTableWidgetItem(amount_text)
                amount_item.setForeground(amount_color)
                self.history_table.setItem(i, 2, amount_item)
                self.history_table.setItem(i, 3, QTableWidgetItem(trans.get("description", "-")))
        except Exception as e:
            print(f"Ошибка загрузки транзакций: {e}")

    def quick_pay_by_ticket(self, amount):
        """Быстрая оплата по талону"""
        current_balance = api_client.get_meal_balance(self.user_id)

        if current_balance < amount:
            QMessageBox.warning(self.parent_window, "Ошибка",
                                f"Недостаточно средств!\n\n"
                                f"Текущий баланс: {current_balance:.2f} руб.\n"
                                f"Необходимо: {amount} руб.\n\n"
                                f"Пополните баланс и попробуйте снова.")
            return

        meal_map = {85: "Завтрак", 120: "Обед", 75: "Полдник", 200: "Комплексный обед"}
        meal_type = meal_map.get(amount, "Питание")

        reply = QMessageBox.question(
            self.parent_window, "Подтверждение оплаты",
            f"Подтвердите списание средств:\n\n"
            f"{meal_type}\n"
            f"Сумма: {amount} руб.\n"
            f"Баланс после списания: {current_balance - amount:.2f} руб.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                if api_client.withdraw_meal(self.user_id, amount, f"Оплата: {meal_type}"):
                    new_balance = api_client.get_meal_balance(self.user_id)
                    self.balance_label.setText(f"{new_balance:.2f} руб.")
                    self.load_wallet_data()
                    QMessageBox.information(self.parent_window, "Успех",
                                            f"Оплата произведена!\n\n"
                                            f"{meal_type}\n"
                                            f"Списано: {amount} руб.\n"
                                            f"Остаток: {new_balance:.2f} руб.")
                else:
                    QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось произвести оплату")
            except Exception as e:
                QMessageBox.critical(self.parent_window, "Ошибка", f"Ошибка: {str(e)}")

    def topup_balance(self):
        dialog = QDialog(self.parent_window)
        dialog.setWindowTitle("Пополнение баланса")
        dialog.setFixedSize(400, 300)
        layout = QVBoxLayout(dialog)

        amount_spin = QSpinBox()
        amount_spin.setRange(10, 10000)
        amount_spin.setValue(100)
        amount_spin.setSuffix(" руб.")

        payment_method = QComboBox()
        payment_method.addItems(["Банковская карта", "СБП", "Наличные"])

        layout.addWidget(QLabel("Сумма пополнения:"))
        layout.addWidget(amount_spin)
        layout.addWidget(QLabel("Способ оплаты:"))
        layout.addWidget(payment_method)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec():
            if api_client.topup_meal(self.user_id, amount_spin.value()):
                QMessageBox.information(self.parent_window, "Успех", f"Баланс пополнен на {amount_spin.value()} руб.!")
                balance = api_client.get_meal_balance(self.user_id)
                self.balance_label.setText(f"💰 Текущий баланс: {balance:.2f} руб.")
            else:
                QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось пополнить баланс")

    # ==================== 6. ОТЧЕТЫ ====================
    def reports_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Отчеты")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        # Вкладка "Пользователи"
        users_tab = QWidget()
        users_layout = QVBoxLayout(users_tab)
        users_stats_group = QGroupBox("Статистика пользователей")
        users_stats_group.setStyleSheet(self._group_style())
        users_stats_layout = QFormLayout(users_stats_group)

        users = api_client.get_users()
        total_users = len(users)
        admin_count = len([u for u in users if "admin" in u.get("roles", [])])
        teacher_count = len([u for u in users if "teacher" in u.get("roles", [])])
        student_count = len([u for u in users if "student" in u.get("roles", [])])
        parent_count = len([u for u in users if "parent" in u.get("roles", [])])

        users_stats_layout.addRow("Всего пользователей:", QLabel(str(total_users)))
        users_stats_layout.addRow("Администраторов:", QLabel(str(admin_count)))
        users_stats_layout.addRow("Учителей:", QLabel(str(teacher_count)))
        users_stats_layout.addRow("Учеников:", QLabel(str(student_count)))
        users_stats_layout.addRow("Родителей:", QLabel(str(parent_count)))

        users_layout.addWidget(users_stats_group)
        users_layout.addStretch()
        tabs.addTab(users_tab, "Пользователи")

        # Вкладка "Ключи"
        keys_tab = QWidget()
        keys_layout = QVBoxLayout(keys_tab)
        keys_stats_group = QGroupBox("Статистика ключей")
        keys_stats_group.setStyleSheet(self._group_style())
        keys_stats_layout = QFormLayout(keys_stats_group)

        keys = api_client.get_keys()
        total_keys = len(keys)
        available_keys = len([k for k in keys if k.get("status") == "available"])
        issued_keys = len([k for k in keys if k.get("status") == "issued"])

        keys_stats_layout.addRow("Всего ключей:", QLabel(str(total_keys)))
        keys_stats_layout.addRow("Доступно:", QLabel(str(available_keys)))
        keys_stats_layout.addRow("Выдано:", QLabel(str(issued_keys)))

        keys_layout.addWidget(keys_stats_group)
        keys_layout.addStretch()
        tabs.addTab(keys_tab, "Ключи")

        # Вкладка "Библиотека"
        library_tab = QWidget()
        library_layout = QVBoxLayout(library_tab)
        library_stats_group = QGroupBox("Статистика библиотеки")
        library_stats_group.setStyleSheet(self._group_style())
        library_stats_layout = QFormLayout(library_stats_group)

        books = api_client.get_books()
        total_books = len(books)

        library_stats_layout.addRow("Всего книг:", QLabel(str(total_books)))

        library_layout.addWidget(library_stats_group)
        library_layout.addStretch()
        tabs.addTab(library_tab, "Библиотека")

        layout.addWidget(tabs)

        export_btn = QPushButton("📎 Экспортировать отчет")
        export_btn.setFixedSize(200, 40)
        export_btn.setStyleSheet(self._button_style_primary())
        export_btn.clicked.connect(lambda: QMessageBox.information(self, "Экспорт", "Функция экспорта в разработке"))
        layout.addWidget(export_btn)

        return page

    # ==================== 7. НАСТРОЙКИ ====================
    def settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Настройки системы")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        # Вкладка "Уведомления"
        notif_tab = QWidget()
        notif_layout = QVBoxLayout(notif_tab)
        notif_group = QGroupBox("Типы уведомлений")
        notif_group.setStyleSheet(self._group_style())
        notif_group_layout = QVBoxLayout(notif_group)

        self.notif_users = QCheckBox("О новых пользователях")
        self.notif_keys = QCheckBox("О выдаче ключей")
        self.notif_system = QCheckBox("Системные уведомления")

        self.notif_users.setChecked(True)
        self.notif_keys.setChecked(True)
        self.notif_system.setChecked(True)

        notif_group_layout.addWidget(self.notif_users)
        notif_group_layout.addWidget(self.notif_keys)
        notif_group_layout.addWidget(self.notif_system)

        notif_layout.addWidget(notif_group)
        notif_layout.addStretch()
        tabs.addTab(notif_tab, "Уведомления")

        layout.addWidget(tabs)

        save_btn = QPushButton("Сохранить настройки")
        save_btn.setFixedSize(200, 40)
        save_btn.setStyleSheet(self._button_style_success())
        save_btn.clicked.connect(lambda: QMessageBox.information(self, "Успех", "Настройки сохранены!"))
        layout.addWidget(save_btn)

        return page

    # ==================== 8. УВЕДОМЛЕНИЯ ====================
    def notifications_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Уведомления")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(10)

        notifications = api_client.get_notifications()
        for notif in notifications:
            notif_widget = QFrame()
            bg_color = "#F8F9FA" if notif.get("is_read", False) else "#E8F0FE"
            notif_widget.setStyleSheet(f"QFrame {{ background-color: {bg_color}; border: 1px solid #E5E9F0; border-radius: 12px; }}")
            notif_widget.setMinimumHeight(70)
            notif_layout = QHBoxLayout(notif_widget)
            notif_layout.setContentsMargins(15, 10, 15, 10)
            icon_label = QLabel("📌")
            notif_layout.addWidget(icon_label)
            text_layout = QVBoxLayout()
            message_label = QLabel(notif.get("message", ""))
            text_layout.addWidget(message_label)
            time_label = QLabel(notif.get("created_at", ""))
            text_layout.addWidget(time_label)
            notif_layout.addLayout(text_layout, stretch=1)

            if not notif.get("is_read", False):
                mark_btn = QPushButton("✓")
                mark_btn.setFixedSize(30, 30)
                mark_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #28A745;
                        color: white;
                        border: none;
                        border-radius: 15px;
                        font-size: 14px;
                    }
                    QPushButton:hover { background-color: #218838; }
                """)
                mark_btn.clicked.connect(lambda checked, nid=notif.get("id"): self.mark_notification_read(nid))
                notif_layout.addWidget(mark_btn)

            scroll_layout.addWidget(notif_widget)

        scroll_layout.addStretch()
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)

        return page

    def mark_notification_read(self, notification_id):
        if api_client.mark_notification_read(notification_id):
            QMessageBox.information(self, "Успех", "Уведомление отмечено как прочитанное")
            self.notifications_page()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось отметить уведомление")

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================
    def _table_style(self):
        return """
            QTableWidget {
                background-color: white;
                border-radius: 12px;
                gridline-color: #E5E9F0;
                font-family: 'Anonymous Pro';
                font-size: 13px;
            }
            QTableWidget::item { padding: 10px; }
            QHeaderView::section {
                background-color: #F8F9FA;
                font-weight: 500;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #E5E9F0;
            }
        """

    def _group_style(self):
        return """
            QGroupBox {
                font-family: 'Anonymous Pro';
                font-size: 16px;
                font-weight: bold;
                border: 1px solid #E5E9F0;
                border-radius: 12px;
                background-color: white;
                padding-top: 15px;
                margin-top: 10px;
            }
        """

    def _tab_style(self):
        return """
            QTabWidget::pane {
                border: 1px solid #E5E9F0;
                border-radius: 12px;
                background-color: white;
            }
            QTabBar::tab {
                font-family: 'Anonymous Pro';
                font-size: 14px;
                padding: 10px 20px;
                background-color: #F5F7FA;
                border-radius: 8px;
            }
            QTabBar::tab:selected {
                background-color: #114F99;
                color: white;
            }
        """

    def _button_style_primary(self):
        return """
            QPushButton {
                background-color: #114F99;
                color: white;
                border: none;
                border-radius: 8px;
                font-family: 'Anonymous Pro';
                font-size: 13px;
                font-weight: bold;
                padding: 8px 15px;
            }
            QPushButton:hover { background-color: #0B3D73; }
        """

    def _button_style_success(self):
        return """
            QPushButton {
                background-color: #28A745;
                color: white;
                border: none;
                border-radius: 8px;
                font-family: 'Anonymous Pro';
                font-size: 13px;
                font-weight: bold;
                padding: 8px 15px;
            }
            QPushButton:hover { background-color: #218838; }
        """

    def _button_style_outline(self):
        return """
            QPushButton {
                background-color: transparent;
                color: #114F99;
                border: 1px solid #114F99;
                border-radius: 8px;
                font-family: 'Anonymous Pro';
                font-size: 13px;
                padding: 8px 15px;
            }
            QPushButton:hover { background-color: rgba(17, 79, 153, 0.1); }
        """


class AdminMainWindow(BaseMainWindow):
    role_changed = pyqtSignal(str)

    def __init__(self, user_id: int, user_name: str, user_surname: str,
                 current_role: str = "admin", available_roles: list = None,
                 email: str = "", phone: str = ""):
        if available_roles is None:
            available_roles = ["admin"]

        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone)
        self.role_changed.connect(self.switch_role)
        self.create_pages()

    def switch_role(self, new_role):
        print(f"AdminMainWindow: передаем сигнал смены роли на {new_role}")
        self.role_changed.emit(new_role)

    def create_side_menu(self):
        from PyQt6.QtWidgets import QVBoxLayout, QPushButton

        side_menu = QFrame()
        side_menu.setObjectName("sideMenu")
        side_menu.setFixedWidth(280)
        side_menu.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #114F99, stop:1 #0B2249);
                border: none;
            }
        """)

        side_layout = QVBoxLayout(side_menu)
        side_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side_layout.setSpacing(12)
        side_layout.setContentsMargins(0, 0, 0, 0)

        side_layout.addStretch()

        menu_items = [
            ("Главная", 0),
            ("Пользователи", 1),
            ("Пропускная система", 2),
            ("Ключница", 3),
            ("Кошелек", 4),
            ("Отчеты", 5),
            ("Настройки", 6),
            ("Уведомления", 7),
            ("Мой профиль", 8)
        ]

        self.menu_buttons = {}

        for text, index in menu_items:
            btn = QPushButton(text)
            btn.setFixedSize(220, 45)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background: rgba(208, 208, 208, 0.21);
                    border: 1px solid #8D8080;
                    border-radius: 22px;
                    font-family: 'Anonymous Pro';
                    font-size: 16px;
                    color: #FFFFFF;
                    text-align: center;
                }
                QPushButton:hover {
                    background: rgba(208, 208, 208, 0.35);
                    border: 1px solid #FFFFFF;
                }
            """)
            btn.clicked.connect(lambda checked, idx=index: self.switch_page(idx))
            side_layout.addWidget(btn)
            self.menu_buttons[index] = btn
            side_layout.addSpacing(8)

        side_layout.addStretch()
        side_layout.addSpacing(30)

        return side_menu

    def create_pages(self):
        admin_pages = AdminPages(self.user_id)
        admin_pages.parent_window = self
        self.pages = {
            0: admin_pages.dashboard_page(),
            1: admin_pages.users_page(),
            2: admin_pages.attendance_page(),
            3: admin_pages.keys_page(),
            4: admin_pages.wallet_page(),
            5: admin_pages.reports_page(),
            6: admin_pages.settings_page(),
            7: admin_pages.notifications_page(),
            8: self.create_profile_page(),
        }
        for widget in self.pages.values():
            self.content_stack.addWidget(widget)

    def refresh_dashboard(self):
        """Обновить главную страницу"""
        if 0 in self.pages:
            admin_pages = AdminPages(self.user_id)
            admin_pages.parent_window = self
            new_page = admin_pages.dashboard_page()
            old_page = self.pages[0]
            self.content_stack.removeWidget(old_page)
            old_page.deleteLater()
            self.pages[0] = new_page
            self.content_stack.addWidget(new_page)
            # Если сейчас активна главная страница, показываем её
            if self.content_stack.currentWidget() == old_page:
                self.content_stack.setCurrentWidget(new_page)

    def switch_page(self, index):
        if index in self.pages:
            self.content_stack.setCurrentWidget(self.pages[index])
            for idx, btn in self.menu_buttons.items():
                if idx == index:
                    btn.setStyleSheet("""
                        QPushButton {
                            background: rgba(208, 208, 208, 0.35);
                            border: 1px solid #FFFFFF;
                            border-radius: 22px;
                            font-family: 'Anonymous Pro';
                            font-size: 16px;
                            color: #FFFFFF;
                            text-align: center;
                        }
                    """)
                else:
                    btn.setStyleSheet("""
                        QPushButton {
                            background: rgba(208, 208, 208, 0.21);
                            border: 1px solid #8D8080;
                            border-radius: 22px;
                            font-family: 'Anonymous Pro';
                            font-size: 16px;
                            color: #FFFFFF;
                            text-align: center;
                        }
                    """)

    def closeEvent(self, event):
        event.accept()