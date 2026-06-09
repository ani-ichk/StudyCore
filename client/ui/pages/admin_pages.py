"""Страницы для администратора - работа только через API"""

from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QFrame, QGroupBox, QComboBox, QLineEdit,
    QMessageBox, QFormLayout, QCheckBox, QSpinBox, QDialog, QDialogButtonBox,
    QListWidget, QListWidgetItem, QDateEdit, QApplication, QInputDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor, QPixmap

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow
from client.ui.modules import AttendanceWidget, MealWidget, ReportsWidget, SettingsWidget, AdminNotificationsWidget


class AddUserDialog(QDialog):
    """Диалог добавления нового пользователя"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление пользователя")
        self.setFixedSize(550, 800)
        self.all_students = []
        self.all_classes = []
        self.all_subjects = []
        self._setup_ui()
        self._load_students()
        self._load_classes()
        self._load_subjects()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        # Основные поля
        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("Логин (мин. 3 символа)")

        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("Пароль (мин. 8 символов)")

        self.confirm_password_edit = QLineEdit()
        self.confirm_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_edit.setPlaceholderText("Подтвердите пароль")

        self.surname_edit = QLineEdit()
        self.surname_edit.setPlaceholderText("Фамилия")

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Имя")

        self.patronymic_edit = QLineEdit()
        self.patronymic_edit.setPlaceholderText("Отчество (необязательно)")

        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("example@mail.ru")

        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("+7 (XXX) XXX-XX-XX")

        # Список ролей
        self.roles_list = QListWidget()
        self.roles_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.roles_list.setMaximumHeight(100)
        self.roles_list.itemSelectionChanged.connect(self._on_role_selection_changed)

        role_display = {
            "admin": "Администратор", "teacher": "Учитель", "student": "Ученик",
            "parent": "Родитель", "deputy": "Завуч", "security": "Охранник",
            "cashier": "Кассир", "librarian": "Библиотекарь", "director": "Директор", "staff": "Персонал"
        }

        for role in role_display.keys():
            item = QListWidgetItem(role_display[role])
            item.setData(Qt.ItemDataRole.UserRole, role)
            self.roles_list.addItem(item)

        # Добавление полей в форму
        form_layout.addRow("Логин:", self.login_edit)
        form_layout.addRow("Пароль:", self.password_edit)
        form_layout.addRow("Подтверждение пароля:", self.confirm_password_edit)
        form_layout.addRow("Фамилия:", self.surname_edit)
        form_layout.addRow("Имя:", self.name_edit)
        form_layout.addRow("Отчество:", self.patronymic_edit)
        form_layout.addRow("Email:", self.email_edit)
        form_layout.addRow("Телефон:", self.phone_edit)
        form_layout.addRow("Роли (можно выбрать несколько):", self.roles_list)

        # Дополнительные поля для ученика
        self._create_student_group(form_layout)

        # Дополнительные поля для родителя
        self._create_parent_group(form_layout)

        # Дополнительные поля для учителя
        self._create_teacher_group(form_layout)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _create_student_group(self, form_layout: QFormLayout) -> None:
        """Создание группы полей для ученика"""
        self.student_group = QGroupBox("Информация об ученике")
        self.student_group.setVisible(False)
        student_layout = QVBoxLayout(self.student_group)

        self.student_class_combo = QComboBox()
        self.student_class_combo.addItem("-- Выберите класс --", None)
        student_layout.addWidget(QLabel("Класс:"))
        student_layout.addWidget(self.student_class_combo)

        self.student_birth_date = QDateEdit()
        self.student_birth_date.setDate(QDate.currentDate().addYears(-10))
        self.student_birth_date.setCalendarPopup(True)
        student_layout.addWidget(QLabel("Дата рождения:"))
        student_layout.addWidget(self.student_birth_date)

        self.student_enrollment_date = QDateEdit()
        self.student_enrollment_date.setDate(QDate.currentDate())
        self.student_enrollment_date.setCalendarPopup(True)
        student_layout.addWidget(QLabel("Дата поступления:"))
        student_layout.addWidget(self.student_enrollment_date)

        form_layout.addRow(self.student_group)

    def _create_parent_group(self, form_layout: QFormLayout) -> None:
        """Создание группы полей для родителя"""
        self.parent_group = QGroupBox("Привязка к ребенку (для родителя)")
        self.parent_group.setVisible(False)
        parent_layout = QVBoxLayout(self.parent_group)

        self.child_combo = QComboBox()
        self.child_combo.addItem("-- Выберите ребенка --", None)
        parent_layout.addWidget(QLabel("Ребенок:"))
        parent_layout.addWidget(self.child_combo)

        form_layout.addRow(self.parent_group)

    def _create_teacher_group(self, form_layout: QFormLayout) -> None:
        """Создание группы полей для учителя"""
        self.teacher_group = QGroupBox("Привязка к классу и предметам (для учителя)")
        self.teacher_group.setVisible(False)
        teacher_layout = QVBoxLayout(self.teacher_group)

        self.teacher_class_combo = QComboBox()
        self.teacher_class_combo.addItem("-- Не назначен --", None)
        teacher_layout.addWidget(QLabel("Классное руководство:"))
        teacher_layout.addWidget(self.teacher_class_combo)

        self.teacher_subjects_list = QListWidget()
        self.teacher_subjects_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.teacher_subjects_list.setMaximumHeight(80)
        teacher_layout.addWidget(QLabel("Предметы (можно выбрать несколько):"))
        teacher_layout.addWidget(self.teacher_subjects_list)

        form_layout.addRow(self.teacher_group)

    def get_selected_roles(self) -> List[str]:
        """Получение списка выбранных ролей"""
        roles = []
        for i in range(self.roles_list.count()):
            item = self.roles_list.item(i)
            if item.isSelected():
                roles.append(item.data(Qt.ItemDataRole.UserRole))
        return roles

    def _on_role_selection_changed(self) -> None:
        """Обработка изменения выбора ролей"""
        selected_roles = self.get_selected_roles()

        if "student" in selected_roles and len(selected_roles) > 1:
            self._clear_other_roles("student")
            QMessageBox.warning(self, "Несовместимые роли", "Ученик не может иметь другие роли. Лишние роли сняты.")
        elif "admin" in selected_roles and len(selected_roles) > 1:
            self._clear_other_roles("admin")
            QMessageBox.warning(self, "Несовместимые роли", "Администратор не может иметь другие роли. Лишние роли сняты.")
        elif "teacher" in selected_roles and "student" in selected_roles:
            self._deselect_role("student")
            QMessageBox.warning(self, "Несовместимые роли", "Учитель не может быть учеником. Роль 'Ученик' снята.")

        self.student_group.setVisible("student" in selected_roles)
        self.parent_group.setVisible("parent" in selected_roles)
        self.teacher_group.setVisible("teacher" in selected_roles)

    def _clear_other_roles(self, keep_role: str) -> None:
        """Снятие всех ролей кроме указанной"""
        for i in range(self.roles_list.count()):
            item = self.roles_list.item(i)
            role = item.data(Qt.ItemDataRole.UserRole)
            if role != keep_role and item.isSelected():
                item.setSelected(False)

    def _deselect_role(self, role_name: str) -> None:
        """Снятие выбора указанной роли"""
        for i in range(self.roles_list.count()):
            item = self.roles_list.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == role_name and item.isSelected():
                item.setSelected(False)

    def _load_students(self) -> None:
        """Загрузка списка учеников"""
        try:
            users = api_client.get_users()
            self.all_students = [u for u in users if "student" in u.get("roles", [])]
            self.child_combo.clear()
            self.child_combo.addItem("-- Выберите ребенка --", None)
            for student in self.all_students:
                name = f"{student.get('surname', '')} {student.get('name', '')} (ID: {student.get('id')})"
                self.child_combo.addItem(name, student.get("id"))
        except Exception as e:
            print(f"Load students error: {e}")

    def _load_classes(self) -> None:
        """Загрузка списка классов"""
        try:
            self.all_classes = api_client.get_classes_list()

            self.student_class_combo.clear()
            self.student_class_combo.addItem("-- Выберите класс --", None)
            for cls in self.all_classes:
                self.student_class_combo.addItem(cls.get("name", f"Класс {cls['id']}"), cls["id"])

            self.teacher_class_combo.clear()
            self.teacher_class_combo.addItem("-- Не назначен --", None)
            for cls in self.all_classes:
                self.teacher_class_combo.addItem(cls.get("name", f"Класс {cls['id']}"), cls["id"])
        except Exception as e:
            print(f"Load classes error: {e}")

    def _load_subjects(self) -> None:
        """Загрузка списка предметов"""
        try:
            self.all_subjects = api_client.get_subjects()
            self.teacher_subjects_list.clear()
            for subject in self.all_subjects:
                item = QListWidgetItem(subject.get("name", str(subject.get("id"))))
                item.setData(Qt.ItemDataRole.UserRole, subject.get("id"))
                self.teacher_subjects_list.addItem(item)
        except Exception as e:
            print(f"Load subjects error: {e}")

    def _validate_form(self) -> bool:
        """Валидация всех полей формы"""
        login = self.login_edit.text().strip()
        if not login or len(login) < 3:
            QMessageBox.warning(self, "Ошибка", "Логин должен содержать минимум 3 символа!")
            return False

        password = self.password_edit.text()
        confirm = self.confirm_password_edit.text()
        if not password:
            QMessageBox.warning(self, "Ошибка", "Пароль не может быть пустым!")
            return False
        if len(password) < 8:
            QMessageBox.warning(self, "Ошибка", "Пароль должен содержать минимум 8 символов!")
            return False
        if password != confirm:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают!")
            return False

        surname = self.surname_edit.text().strip()
        name = self.name_edit.text().strip()
        if not surname or not name:
            QMessageBox.warning(self, "Ошибка", "Фамилия и имя не могут быть пустыми!")
            return False

        if not self.get_selected_roles():
            QMessageBox.warning(self, "Ошибка", "Выберите хотя бы одну роль!")
            return False

        if "student" in self.get_selected_roles() and not self.student_class_combo.currentData():
            QMessageBox.warning(self, "Ошибка", "Выберите класс для ученика!")
            return False

        if "parent" in self.get_selected_roles() and not self.child_combo.currentData():
            QMessageBox.warning(self, "Ошибка", "Выберите ребенка для родителя!")
            return False

        return True

    def _on_accept(self) -> None:
        """Обработчик подтверждения"""
        if self._validate_form():
            self.accept()

    def get_user_data(self) -> Optional[Dict]:
        """Получение данных пользователя из формы"""
        selected_roles = self.get_selected_roles()

        data = {
            'login': self.login_edit.text().strip(),
            'password': self.password_edit.text(),
            'surname': self.surname_edit.text().strip(),
            'name': self.name_edit.text().strip(),
            'patronymic': self.patronymic_edit.text().strip() or None,
            'email': self.email_edit.text().strip() or None,
            'phone': self.phone_edit.text().strip() or None,
            'role_names': selected_roles
        }

        if "student" in selected_roles:
            class_id = self.student_class_combo.currentData()
            if class_id:
                data['class_id'] = class_id
            data['birth_date'] = self.student_birth_date.date().toPyDate().isoformat()
            data['enrollment_date'] = self.student_enrollment_date.date().toPyDate().isoformat()

        if "parent" in selected_roles:
            child_id = self.child_combo.currentData()
            if child_id:
                data['child_id'] = child_id

        if "teacher" in selected_roles:
            class_id = self.teacher_class_combo.currentData()
            if class_id:
                data['class_teacher_id'] = class_id

            subject_ids = []
            for i in range(self.teacher_subjects_list.count()):
                item = self.teacher_subjects_list.item(i)
                if item.isSelected():
                    subject_ids.append(item.data(Qt.ItemDataRole.UserRole))
            if subject_ids:
                data['subject_ids'] = subject_ids

        return data


class EditUserDialog(QDialog):
    """Диалог редактирования пользователя"""

    def __init__(self, user_data: dict, parent=None):
        super().__init__(parent)
        self.user_data = user_data
        self.original_login = user_data.get("login", "")
        self.user_roles = user_data.get("roles", [])
        self.user_id = user_data.get("id")
        self.setWindowTitle(f"Редактирование пользователя - {self.original_login}")
        self.setFixedSize(550, 750)
        self.all_students = []
        self.all_classes = []
        self.all_subjects = []
        self._setup_ui()
        self._load_students()
        self._load_classes()
        self._load_subjects()
        self._load_current_relations()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.login_edit = QLineEdit()
        self.login_edit.setText(self.user_data.get("login", ""))
        form_layout.addRow("Логин:", self.login_edit)

        self.new_password_edit = QLineEdit()
        self.new_password_edit.setPlaceholderText("Оставьте пустым, чтобы не менять")
        self.new_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("Новый пароль:", self.new_password_edit)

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

        # Список ролей
        self.roles_list = QListWidget()
        self.roles_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.roles_list.setMaximumHeight(100)
        self.roles_list.itemSelectionChanged.connect(self._on_role_selection_changed)

        role_display = {
            "admin": "Администратор", "teacher": "Учитель", "student": "Ученик",
            "parent": "Родитель", "deputy": "Завуч", "security": "Охранник",
            "cashier": "Кассир", "librarian": "Библиотекарь", "director": "Директор", "staff": "Персонал"
        }

        current_roles = self.user_data.get("roles", [])
        for role in role_display.keys():
            item = QListWidgetItem(role_display[role])
            item.setData(Qt.ItemDataRole.UserRole, role)
            if role in current_roles:
                item.setSelected(True)
            self.roles_list.addItem(item)

        form_layout.addRow("Роли:", self.roles_list)

        self.parent_group = QGroupBox("Привязка к ребенку (для родителя)")
        self.parent_group.setVisible("parent" in self.user_roles)
        parent_layout = QVBoxLayout(self.parent_group)
        self.child_combo = QComboBox()
        self.child_combo.addItem("-- Выберите ребенка --", None)
        parent_layout.addWidget(QLabel("Ребенок:"))
        parent_layout.addWidget(self.child_combo)
        form_layout.addRow(self.parent_group)

        self.teacher_group = QGroupBox("Привязка к классу и предметам (для учителя)")
        self.teacher_group.setVisible("teacher" in self.user_roles)
        teacher_layout = QVBoxLayout(self.teacher_group)

        self.teacher_class_combo = QComboBox()
        self.teacher_class_combo.addItem("-- Не назначен --", None)
        teacher_layout.addWidget(QLabel("Классное руководство:"))
        teacher_layout.addWidget(self.teacher_class_combo)

        self.teacher_subjects_list = QListWidget()
        self.teacher_subjects_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.teacher_subjects_list.setMaximumHeight(80)
        teacher_layout.addWidget(QLabel("Предметы (можно выбрать несколько):"))
        teacher_layout.addWidget(self.teacher_subjects_list)

        form_layout.addRow(self.teacher_group)

        layout.addWidget(form_widget)

        info_label = QLabel("Для смены пароля введите новый пароль (мин. 8 символов). Старый пароль не требуется.")
        info_label.setStyleSheet("color: #6C7A8A; font-size: 11px;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        self.error_label = QLabel()
        self.error_label.setStyleSheet("color: #DC3545; font-size: 11px;")
        self.error_label.setVisible(False)
        layout.addWidget(self.error_label)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_role_selection_changed(self) -> None:
        """Обработка изменения выбора ролей"""
        selected_roles = []
        for i in range(self.roles_list.count()):
            item = self.roles_list.item(i)
            if item.isSelected():
                selected_roles.append(item.data(Qt.ItemDataRole.UserRole))

        if "student" in selected_roles and len(selected_roles) > 1:
            self._clear_other_roles("student")
            QMessageBox.warning(self, "Несовместимые роли", "Ученик не может иметь другие роли. Лишние роли сняты.")
        elif "admin" in selected_roles and len(selected_roles) > 1:
            self._clear_other_roles("admin")
            QMessageBox.warning(self, "Несовместимые роли", "Администратор не может иметь другие роли. Лишние роли сняты.")
        elif "teacher" in selected_roles and "student" in selected_roles:
            self._deselect_role("student")
            QMessageBox.warning(self, "Несовместимые роли", "Учитель не может быть учеником. Роль 'Ученик' снята.")

        if hasattr(self, 'parent_group'):
            self.parent_group.setVisible("parent" in selected_roles)
        if hasattr(self, 'teacher_group'):
            self.teacher_group.setVisible("teacher" in selected_roles)

    def _clear_other_roles(self, keep_role: str) -> None:
        """Снятие всех ролей кроме указанной"""
        for i in range(self.roles_list.count()):
            item = self.roles_list.item(i)
            role = item.data(Qt.ItemDataRole.UserRole)
            if role != keep_role and item.isSelected():
                item.setSelected(False)

    def _deselect_role(self, role_name: str) -> None:
        """Снятие выбора указанной роли"""
        for i in range(self.roles_list.count()):
            item = self.roles_list.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == role_name and item.isSelected():
                item.setSelected(False)

    def _load_students(self) -> None:
        """Загрузка списка учеников"""
        try:
            users = api_client.get_users()
            self.all_students = [u for u in users if "student" in u.get("roles", [])]
            self.child_combo.clear()
            self.child_combo.addItem("-- Выберите ребенка --", None)
            for student in self.all_students:
                name = f"{student.get('surname', '')} {student.get('name', '')} (ID: {student.get('id')})"
                self.child_combo.addItem(name, student.get("id"))
        except Exception as e:
            print(f"Load students error: {e}")

    def _load_classes(self) -> None:
        """Загрузка списка классов"""
        try:
            self.all_classes = api_client.get_classes_list()
            self.teacher_class_combo.clear()
            self.teacher_class_combo.addItem("-- Не назначен --", None)
            for cls in self.all_classes:
                self.teacher_class_combo.addItem(cls.get("name", f"Класс {cls['id']}"), cls["id"])
        except Exception as e:
            print(f"Load classes error: {e}")

    def _load_subjects(self) -> None:
        """Загрузка списка предметов"""
        try:
            self.all_subjects = api_client.get_subjects()
            self.teacher_subjects_list.clear()
            for subject in self.all_subjects:
                item = QListWidgetItem(subject.get("name", subject.get("id")))
                item.setData(Qt.ItemDataRole.UserRole, subject.get("id"))
                self.teacher_subjects_list.addItem(item)
        except Exception as e:
            print(f"Load subjects error: {e}")

    def _load_current_relations(self) -> None:
        """Загрузка текущих связей пользователя"""
        if "parent" in self.user_roles:
            children = api_client.get_parent_children(self.user_id)
            if children:
                for child in children:
                    child_id = child.get("user_id")
                    for i in range(self.child_combo.count()):
                        if self.child_combo.itemData(i) == child_id:
                            self.child_combo.setCurrentIndex(i)
                            break

        if "teacher" in self.user_roles:
            my_class = api_client.get_my_class(self.user_id)
            if my_class:
                for i in range(self.teacher_class_combo.count()):
                    if self.teacher_class_combo.itemData(i) == my_class.get("id"):
                        self.teacher_class_combo.setCurrentIndex(i)
                        break

            subjects = api_client.get_teacher_subjects(self.user_id)
            subject_ids = subjects if isinstance(subjects, list) else []
            for i in range(self.teacher_subjects_list.count()):
                item = self.teacher_subjects_list.item(i)
                if item.data(Qt.ItemDataRole.UserRole) in subject_ids:
                    item.setSelected(True)

    def _on_accept(self) -> None:
        """Обработчик подтверждения"""
        new_login = self.login_edit.text().strip()
        new_password = self.new_password_edit.text().strip()
        confirm = self.confirm_password_edit.text().strip()

        if not new_login:
            self.error_label.setText("Логин не может быть пустым!")
            self.error_label.setVisible(True)
            return

        if new_login != self.original_login:
            existing_users = api_client.get_users()
            for user in existing_users:
                if user.get("login") == new_login and user.get("id") != self.user_data.get("id"):
                    self.error_label.setText(f"Пользователь с логином '{new_login}' уже существует!")
                    self.error_label.setVisible(True)
                    return

        if new_password or confirm:
            if not new_password:
                self.error_label.setText("Введите новый пароль!")
                self.error_label.setVisible(True)
                return
            if new_password != confirm:
                self.error_label.setText("Новый пароль и подтверждение не совпадают!")
                self.error_label.setVisible(True)
                return
            if len(new_password) < 8:
                self.error_label.setText("Новый пароль должен содержать минимум 8 символов!")
                self.error_label.setVisible(True)
                return

        self.accept()

    def get_user_data(self) -> Dict:
        """Получение данных пользователя из формы"""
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

        if self.new_password_edit.text().strip():
            data["password"] = self.new_password_edit.text().strip()

        if "parent" in selected_roles:
            child_id = self.child_combo.currentData()
            if child_id:
                data['child_id'] = child_id

        if "teacher" in selected_roles:
            class_id = self.teacher_class_combo.currentData()
            if class_id:
                data['class_teacher_id'] = class_id

            subject_ids = []
            for i in range(self.teacher_subjects_list.count()):
                item = self.teacher_subjects_list.item(i)
                if item.isSelected():
                    subject_ids.append(item.data(Qt.ItemDataRole.UserRole))
            if subject_ids:
                data['subject_ids'] = subject_ids

        return data


class AdminPages:
    """Класс-контейнер для страниц администратора"""

    def __init__(self, user_id: int):
        self.user_id = user_id
        self.parent_window = None
        self.all_users = []
        self.users_table = None
        self.search_input = None
        self.keys_table = None
        self.logs_table = None

    # ==================== 1. ГЛАВНАЯ ====================

    def dashboard_page(self) -> QWidget:
        """Создание страницы главной панели управления"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)

        title = QLabel("Главная")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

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

        activity_title = QLabel("Последние пользователи")
        activity_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 20px;")
        layout.addWidget(activity_title)

        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["ID", "Логин", "ФИО", "Email", "Роли"])
        table.setStyleSheet(self._table_style())
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        users_to_show = users[:10]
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

    def _create_stat_card(self, label: str, value: str) -> QFrame:
        """Создание карточки статистики"""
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

    def users_page(self) -> QWidget:
        """Страница управления пользователями"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Управление пользователями")
        title.setStyleSheet("font-size: 24px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E; margin-bottom: 10px;")
        layout.addWidget(title)

        search_layout = QHBoxLayout()
        search_layout.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по логину, фамилии или имени...")
        self.search_input.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px; font-size: 13px;")
        self.search_input.textChanged.connect(self._filter_users)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        self.users_table = QTableWidget()
        self.users_table.setColumnCount(7)
        self.users_table.setHorizontalHeaderLabels(["ID", "Логин", "Фамилия", "Имя", "Email", "Роли", "Статус"])
        self.users_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.users_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.users_table.setStyleSheet(self._table_style())

        column_widths = [50, 120, 120, 120, 180, 150, 80]
        for col, width in enumerate(column_widths):
            self.users_table.setColumnWidth(col, width)

        self.users_table.horizontalHeader().setStretchLastSection(True)
        self.users_table.setMinimumHeight(400)
        layout.addWidget(self.users_table)

        buttons_layout = self._create_user_buttons()
        layout.addLayout(buttons_layout)

        self._load_users_table()
        return page

    def _create_user_buttons(self) -> QHBoxLayout:
        """Создание панели кнопок управления пользователями"""
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)
        buttons_layout.setContentsMargins(0, 10, 0, 0)

        add_btn = QPushButton("Добавить пользователя")
        add_btn.setFixedSize(160, 35)
        add_btn.setStyleSheet(self._button_style("success"))
        add_btn.clicked.connect(lambda: self._add_user())
        buttons_layout.addWidget(add_btn)

        edit_btn = QPushButton("Редактировать")
        edit_btn.setFixedSize(140, 35)
        edit_btn.setStyleSheet(self._button_style("primary"))
        edit_btn.clicked.connect(lambda: self._edit_selected_user())
        buttons_layout.addWidget(edit_btn)

        delete_btn = QPushButton("Удалить")
        delete_btn.setFixedSize(120, 35)
        delete_btn.setStyleSheet(self._button_style("danger"))
        delete_btn.clicked.connect(lambda: self._delete_selected_user())
        buttons_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(110, 35)
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(lambda: self._load_users_table())
        buttons_layout.addWidget(refresh_btn)

        buttons_layout.addStretch()
        return buttons_layout

    def _load_users_table(self) -> None:
        """Загрузка таблицы пользователей"""
        try:
            users = api_client.get_users()
            self.all_users = users
            self._update_user_table(users)
        except Exception as e:
            if self.parent_window:
                QMessageBox.warning(self.parent_window, "Ошибка", f"Не удалось загрузить пользователей: {str(e)}")

    def _update_user_table(self, users: List[Dict]) -> None:
        """Обновление отображения таблицы пользователей"""
        self.users_table.setRowCount(len(users))
        for i, user in enumerate(users):
            self.users_table.setItem(i, 0, QTableWidgetItem(str(user.get("id", ""))))
            self.users_table.setItem(i, 1, QTableWidgetItem(user.get("login", "")))
            self.users_table.setItem(i, 2, QTableWidgetItem(user.get("surname", "")))
            self.users_table.setItem(i, 3, QTableWidgetItem(user.get("name", "")))
            self.users_table.setItem(i, 4, QTableWidgetItem(user.get("email", "-")))
            self.users_table.setItem(i, 5, QTableWidgetItem(", ".join(user.get("roles", []))))

            is_active = user.get("is_active", True)
            status_text = "Активен" if is_active else "Неактивен"
            status_item = QTableWidgetItem(status_text)
            status_item.setForeground(QColor("#28A745") if is_active else QColor("#DC3545"))
            self.users_table.setItem(i, 6, status_item)

    def _filter_users(self) -> None:
        """Фильтрация пользователей по поиску"""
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

    def _add_user(self) -> None:
        """Добавление нового пользователя"""
        dialog = AddUserDialog(self.parent_window)
        if dialog.exec():
            data = dialog.get_user_data()
            if not data:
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
                result = api_client.create_user(user_data)
                if result:
                    QMessageBox.information(self.parent_window, "Успех", f"Пользователь '{data['login']}' добавлен!")
                    self._load_users_table()
                else:
                    QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось добавить пользователя")
            except Exception as e:
                QMessageBox.critical(self.parent_window, "Ошибка", f"Ошибка: {str(e)}")

    def _edit_selected_user(self) -> None:
        """Редактирование выбранного пользователя"""
        if self.parent_window is None:
            QMessageBox.warning(None, "Ошибка", "Внутренняя ошибка: parent_window не установлен")
            return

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
                    QMessageBox.information(self.parent_window, "Успех", f"Пользователь '{user_login}' обновлен!")
                    self._load_users_table()
                else:
                    QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось обновить пользователя")
            except Exception as e:
                QMessageBox.critical(self.parent_window, "Ошибка", f"Ошибка: {str(e)}")

    def _delete_selected_user(self) -> None:
        """Удаление выбранного пользователя"""
        if self.parent_window is None:
            QMessageBox.warning(None, "Ошибка", "Внутренняя ошибка: parent_window не установлен")
            return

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
            self.parent_window, "Подтверждение удаления",
            f"Вы уверены, что хотите удалить пользователя '{user_login}'?\nЭто действие нельзя отменить!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                if api_client.delete_user(user_id):
                    QMessageBox.information(self.parent_window, "Успех", f"Пользователь '{user_login}' удален!")
                    self._load_users_table()
                else:
                    QMessageBox.warning(self.parent_window, "Ошибка", "Не удалось удалить пользователя")
            except Exception as e:
                QMessageBox.critical(self.parent_window, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 3. ПРОПУСКНАЯ СИСТЕМА ====================

    def attendance_page(self) -> QWidget:
        """Страница пропускной системы"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        attendance_widget = AttendanceWidget(self.user_id, self.parent_window)
        layout.addWidget(attendance_widget)
        return page

    # ==================== 4. КЛЮЧНИЦА ====================

    def keys_page(self) -> QWidget:
        """Страница управления ключами"""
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
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_all_keys_data)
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

        # Журнал операций
        logs_group = QGroupBox("Журнал операций с ключами")
        logs_group.setStyleSheet(self._group_style())
        logs_layout = QVBoxLayout(logs_group)

        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(6)
        self.logs_table.setHorizontalHeaderLabels(["Дата и время", "Ключ", "Помещение", "Операция", "Пользователь", "Кто выдал/принял"])
        self.logs_table.setStyleSheet(self._table_style())
        self.logs_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.logs_table.setMinimumHeight(250)
        logs_layout.addWidget(self.logs_table)
        layout.addWidget(logs_group)

        self._load_all_keys_data()
        layout.addStretch()
        return page

    def _load_all_keys_data(self) -> None:
        """Загрузка всех данных о ключах"""
        self._load_keys_table()
        self._load_keys_logs()

    def _load_keys_table(self) -> None:
        """Загрузка таблицы ключей"""
        keys = api_client.get_keys()
        self.keys_table.setRowCount(len(keys))

        for i, key in enumerate(keys):
            self.keys_table.setItem(i, 0, QTableWidgetItem(str(key.get("id", ""))))
            self.keys_table.setItem(i, 1, QTableWidgetItem(key.get("number", "")))
            self.keys_table.setItem(i, 2, QTableWidgetItem(key.get("room_number", "")))

            status = key.get("status", "available")
            if status == "available":
                status_text = "В наличии"
                status_color = QColor("#28A745")
                taken_by = "-"
            elif status == "issued":
                status_text = "Выдан"
                status_color = QColor("#DC3545")
                taken_by = self._get_key_holder(key.get("id"))
            else:
                status_text = "На обслуживании"
                status_color = QColor("#FFA500")
                taken_by = "-"

            status_item = QTableWidgetItem(status_text)
            status_item.setForeground(status_color)
            self.keys_table.setItem(i, 3, status_item)
            self.keys_table.setItem(i, 4, QTableWidgetItem(taken_by))

    def _get_key_holder(self, key_id: int) -> str:
        """Получение имени держателя ключа"""
        logs = api_client.get_key_history(key_id)
        for log in logs:
            if log.get("returned_at") is None:
                return log.get("user_name", "-")
        return "-"

    def _load_keys_logs(self) -> None:
        """Загрузка журнала операций с ключами"""
        keys = api_client.get_keys()
        all_logs = []

        for key in keys:
            logs = api_client.get_key_history(key.get("id"))
            for log in logs:
                all_logs.append({
                    "key_number": key.get("number"),
                    "room": key.get("room_number", ""),
                    "action": log.get("action_type", ""),
                    "user_name": log.get("user_name", ""),
                    "created_at": log.get("created_at", ""),
                    "description": log.get("description", "")
                })

        all_logs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        self.logs_table.setRowCount(len(all_logs))

        for i, log in enumerate(all_logs):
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
            action_text = self._get_action_text(action)
            action_color = self._get_action_color(action)

            action_item = QTableWidgetItem(action_text)
            action_item.setForeground(action_color)
            self.logs_table.setItem(i, 3, action_item)
            self.logs_table.setItem(i, 4, QTableWidgetItem(log.get("user_name", "-")))
            self.logs_table.setItem(i, 5, QTableWidgetItem(log.get("description", "-")))

    def _get_action_text(self, action: str) -> str:
        """Получение текста действия"""
        action_map = {
            "issue": "Выдача", "return": "Возврат", "report_lost": "Потеря"
        }
        if "maintenance" in action:
            return "Обслуживание"
        return action_map.get(action, action)

    def _get_action_color(self, action: str) -> QColor:
        """Получение цвета для действия"""
        color_map = {
            "issue": QColor("#28A745"), "return": QColor("#114F99"),
            "report_lost": QColor("#DC3545")
        }
        if "maintenance" in action:
            return QColor("#FFA500")
        return color_map.get(action, QColor("#6C7A8A"))

    # ==================== 5. КОШЕЛЕК ====================

    def wallet_page(self) -> QWidget:
        """Страница кошелька/питания"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Кошелек / Питание")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        meal_widget = MealWidget(self.user_id, self.parent_window)
        layout.addWidget(meal_widget)
        return page

    # ==================== 6. ОТЧЕТЫ ====================

    def reports_page(self) -> QWidget:
        """Страница отчетов"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        reports_widget = ReportsWidget(self.user_id, self.parent_window)
        layout.addWidget(reports_widget)
        return page

    # ==================== 7. НАСТРОЙКИ ====================

    def settings_page(self) -> QWidget:
        """Страница настроек"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        settings_widget = SettingsWidget(self.parent_window)
        layout.addWidget(settings_widget)
        return page

    # ==================== 8. УВЕДОМЛЕНИЯ ====================

    def notifications_page(self) -> QWidget:
        """Страница управления уведомлениями"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        admin_notifications_widget = AdminNotificationsWidget(self.user_id, self.parent_window)
        layout.addWidget(admin_notifications_widget)
        return page

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

    def _table_style(self) -> str:
        """Стиль таблиц"""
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

    def _group_style(self) -> str:
        """Стиль групп"""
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

    def _button_style(self, level: str = "primary") -> str:
        """Стиль кнопок"""
        styles = {
            "primary": """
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
            """,
            "danger": """
                QPushButton {
                    background-color: #DC3545;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    font-family: 'Anonymous Pro';
                    font-size: 13px;
                    font-weight: bold;
                    padding: 8px 15px;
                }
                QPushButton:hover { background-color: #C82333; }
            """,
            "success": """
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
            """,
            "outline": """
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
        }
        return styles.get(level, styles["primary"])


class AdminMainWindow(BaseMainWindow):
    """Главное окно администратора"""

    role_changed = pyqtSignal(str)

    def __init__(self, user_id: int, user_name: str, user_surname: str,
                 current_role: str = "admin", available_roles: list = None,
                 email: str = "", phone: str = "", patronymic: str = ""):
        if available_roles is None:
            available_roles = ["admin"]

        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone, patronymic)
        self.role_changed.connect(self._switch_role)
        self._create_pages()

    def _switch_role(self, new_role: str) -> None:
        """Переключение роли"""
        print(f"AdminMainWindow: смена роли на {new_role}")
        self.role_changed.emit(new_role)

    def create_side_menu(self) -> QFrame:
        """Создание бокового меню"""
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
            ("Главная", 0), ("Пользователи", 1), ("Пропускная система", 2),
            ("Ключница", 3), ("Кошелек", 4), ("Отчеты", 5),
            ("Уведомления", 6), ("Настройки", 7), ("Мой профиль", 8)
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

    def _create_pages(self) -> None:
        """Создание всех страниц"""
        admin_pages = AdminPages(self.user_id)
        admin_pages.parent_window = self

        self.pages = {
            0: admin_pages.dashboard_page(),
            1: admin_pages.users_page(),
            2: admin_pages.attendance_page(),
            3: admin_pages.keys_page(),
            4: admin_pages.wallet_page(),
            5: admin_pages.reports_page(),
            6: admin_pages.notifications_page(),
            7: admin_pages.settings_page(),
            8: self.create_profile_page(),
        }
        for widget in self.pages.values():
            self.content_stack.addWidget(widget)

    def switch_page(self, index: int) -> None:
        """Переключение между страницами"""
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

    def closeEvent(self, event) -> None:
        """Обработчик закрытия окна"""
        event.accept()