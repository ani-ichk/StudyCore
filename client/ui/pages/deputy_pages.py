"""Главное окно для завуча - работа только через API"""

from datetime import datetime
from typing import Dict, List, Optional
import base64
import csv

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QLineEdit, QGroupBox, QFileDialog, QMessageBox,
    QFrame, QComboBox, QFormLayout, QDialog, QDialogButtonBox, QTabWidget,
    QSpinBox, QApplication, QCheckBox, QInputDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QColor, QPixmap

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow
from client.ui.modules import MealWidget, SettingsWidget, NotificationsWidget


class AddClassDialog(QDialog):
    """Диалог добавления класса"""

    def __init__(self, teachers: list, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление класса")
        self.setFixedSize(450, 400)
        self.teachers = teachers
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Пример: 5А, 10Б")
        form_layout.addRow("Название класса:", self.name_edit)

        self.grade_level = QSpinBox()
        self.grade_level.setRange(1, 11)
        self.grade_level.setValue(5)
        form_layout.addRow("Параллель:", self.grade_level)

        self.letter_edit = QLineEdit()
        self.letter_edit.setPlaceholderText("А, Б, В...")
        self.letter_edit.setMaxLength(1)
        form_layout.addRow("Литера:", self.letter_edit)

        self.teacher_combo = QComboBox()
        self.teacher_combo.addItem("-- Не назначен --", None)
        for teacher in self.teachers:
            name = f"{teacher.get('surname', '')} {teacher.get('name', '')}"
            self.teacher_combo.addItem(name, teacher.get("id"))
        form_layout.addRow("Классный руководитель:", self.teacher_combo)

        self.classroom_edit = QLineEdit()
        self.classroom_edit.setPlaceholderText("Номер кабинета")
        form_layout.addRow("Кабинет:", self.classroom_edit)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self) -> Dict:
        """Получение данных из формы"""
        return {
            "name": self.name_edit.text().strip(),
            "grade_level": self.grade_level.value(),
            "letter": self.letter_edit.text().strip().upper(),
            "class_teacher_id": self.teacher_combo.currentData(),
            "classroom": self.classroom_edit.text().strip()
        }


class EditClassDialog(QDialog):
    """Диалог редактирования класса"""

    def __init__(self, class_data: dict, teachers: list, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Редактирование класса - {class_data.get('name', '')}")
        self.setFixedSize(450, 400)
        self.class_data = class_data
        self.teachers = teachers
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.name_edit = QLineEdit()
        self.name_edit.setText(self.class_data.get("name", ""))
        form_layout.addRow("Название класса:", self.name_edit)

        self.grade_level = QSpinBox()
        self.grade_level.setRange(1, 11)
        self.grade_level.setValue(self.class_data.get("grade_level", 5))
        form_layout.addRow("Параллель:", self.grade_level)

        self.letter_edit = QLineEdit()
        self.letter_edit.setText(self.class_data.get("letter", ""))
        self.letter_edit.setMaxLength(1)
        form_layout.addRow("Литера:", self.letter_edit)

        self.teacher_combo = QComboBox()
        self.teacher_combo.addItem("-- Не назначен --", None)
        for teacher in self.teachers:
            name = f"{teacher.get('surname', '')} {teacher.get('name', '')}"
            self.teacher_combo.addItem(name, teacher.get("id"))

        current_teacher_id = self.class_data.get("class_teacher_id")
        if current_teacher_id:
            for i in range(self.teacher_combo.count()):
                if self.teacher_combo.itemData(i) == current_teacher_id:
                    self.teacher_combo.setCurrentIndex(i)
                    break
        form_layout.addRow("Классный руководитель:", self.teacher_combo)

        self.classroom_edit = QLineEdit()
        self.classroom_edit.setText(self.class_data.get("classroom", ""))
        form_layout.addRow("Кабинет:", self.classroom_edit)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self) -> Dict:
        """Получение данных из формы"""
        return {
            "name": self.name_edit.text().strip(),
            "grade_level": self.grade_level.value(),
            "letter": self.letter_edit.text().strip().upper(),
            "class_teacher_id": self.teacher_combo.currentData(),
            "classroom": self.classroom_edit.text().strip()
        }


class AddLessonDialog(QDialog):
    """Диалог добавления урока в расписание"""

    def __init__(self, class_id: int, class_name: str, subjects: list, teachers: list, rooms: list, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Добавление урока - {class_name}")
        self.setFixedSize(550, 600)
        self.class_id = class_id
        self.subjects = subjects
        self.all_teachers = teachers
        self.rooms = rooms

        self.teacher_subjects = {}
        if hasattr(parent, 'teacher_subjects'):
            self.teacher_subjects = parent.teacher_subjects
        else:
            for teacher in teachers:
                teacher_id = teacher.get("id") or teacher.get("user_id")
                if teacher_id:
                    try:
                        subjects_ids = api_client.get_teacher_subjects(teacher_id)
                        self.teacher_subjects[teacher_id] = subjects_ids
                    except:
                        self.teacher_subjects[teacher_id] = []

        self.lesson_times = {
            1: ("08:30", "09:15"), 2: ("09:25", "10:10"), 3: ("10:20", "11:05"),
            4: ("11:15", "12:00"), 5: ("12:20", "13:05"), 6: ("13:15", "14:00"),
            7: ("14:10", "14:55"), 8: ("15:05", "15:50"),
        }
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        # Предмет
        self.subject_combo = QComboBox()
        self.subject_combo.addItem("-- Выберите предмет --", None)
        for subject in self.subjects:
            self.subject_combo.addItem(subject.get("name", str(subject.get("id"))), subject.get("id"))
        self.subject_combo.currentIndexChanged.connect(self._on_subject_changed)
        form_layout.addRow("Предмет:", self.subject_combo)

        # Учитель
        self.teacher_combo = QComboBox()
        self.teacher_combo.addItem("-- Сначала выберите предмет --", None)
        form_layout.addRow("Учитель:", self.teacher_combo)

        # Кабинет
        self.room_combo = QComboBox()
        self.room_combo.addItem("-- Выберите кабинет --", None)
        for room in self.rooms:
            self.room_combo.addItem(room.get("number", str(room.get("id"))), room.get("id"))
        form_layout.addRow("Кабинет:", self.room_combo)

        # День недели
        self.day_combo = QComboBox()
        self.day_combo.addItems(["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"])
        self.day_combo.currentIndexChanged.connect(self._check_conflicts)
        form_layout.addRow("День недели:", self.day_combo)

        # Номер урока
        self.lesson_number = QComboBox()
        for i in range(1, 9):
            times = self.lesson_times.get(i, ("--:--", "--:--"))
            self.lesson_number.addItem(f"{i} урок ({times[0]} - {times[1]})", i)
        self.lesson_number.currentIndexChanged.connect(self._on_lesson_changed)
        self.lesson_number.currentIndexChanged.connect(self._check_conflicts)
        form_layout.addRow("Номер урока:", self.lesson_number)

        # Время
        self.time_info = QLabel()
        self.time_info.setStyleSheet("color: #114F99; font-size: 13px; font-weight: bold;")
        form_layout.addRow("Время:", self.time_info)

        # Статус конфликтов
        self.conflict_label = QLabel()
        self.conflict_label.setStyleSheet("color: #DC3545; font-size: 12px; padding: 5px;")
        self.conflict_label.setWordWrap(True)
        self.conflict_label.hide()
        form_layout.addRow("Конфликты:", self.conflict_label)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._on_lesson_changed(0)

    def _on_subject_changed(self, index: int) -> None:
        """При выборе предмета - фильтруем учителей"""
        subject_id = self.subject_combo.currentData()
        self.teacher_combo.clear()

        if not subject_id:
            self.teacher_combo.addItem("-- Сначала выберите предмет --", None)
            return

        filtered_teachers = []
        for teacher in self.all_teachers:
            teacher_id = teacher.get("id") or teacher.get("user_id")
            subjects = self.teacher_subjects.get(teacher_id, [])
            if subject_id in subjects:
                filtered_teachers.append(teacher)

        if not filtered_teachers:
            self.teacher_combo.addItem("-- Нет учителей по этому предмету --", None)
        else:
            self.teacher_combo.addItem("-- Выберите учителя --", None)
            for teacher in filtered_teachers:
                teacher_id = teacher.get("id") or teacher.get("user_id")
                name = f"{teacher.get('surname', '')} {teacher.get('name', '')}"
                self.teacher_combo.addItem(name, teacher_id)

        self._check_conflicts()

    def _on_lesson_changed(self, index: int) -> None:
        """При выборе номера урока - обновляем время"""
        lesson_num = self.lesson_number.currentData()
        times = self.lesson_times.get(lesson_num, ("--:--", "--:--"))
        self.time_info.setText(f"{times[0]} - {times[1]}")
        self._check_conflicts()

    def _check_conflicts(self) -> None:
        """Проверка конфликтов расписания"""
        teacher_id = self.teacher_combo.currentData()
        room_id = self.room_combo.currentData()
        day_of_week = self.day_combo.currentIndex() + 1
        lesson_num = self.lesson_number.currentData()

        if not all([teacher_id, room_id, day_of_week, lesson_num]):
            self.conflict_label.hide()
            return

        schedule = api_client.get_schedule(class_id=self.class_id, day_of_week=day_of_week)
        conflicts = []

        for lesson in schedule:
            existing_lesson_num = lesson.get("lesson_number")
            existing_teacher_id = lesson.get("teacher_id")
            existing_room_id = lesson.get("classroom_id")

            if existing_lesson_num == lesson_num:
                conflicts.append(f"В этом классе уже есть урок номер {lesson_num}")

            if existing_teacher_id == teacher_id and existing_lesson_num == lesson_num:
                teacher_name = self._get_teacher_name(teacher_id)
                conflicts.append(f"Учитель {teacher_name} уже ведет урок в это время")

            if existing_room_id == room_id and existing_lesson_num == lesson_num:
                room_number = self._get_room_number(room_id)
                conflicts.append(f"Кабинет {room_number} уже занят в это время")

        if conflicts:
            self.conflict_label.setText("\n".join(conflicts))
            self.conflict_label.show()
        else:
            self.conflict_label.hide()

    def _get_teacher_name(self, teacher_id: int) -> str:
        """Получение имени учителя по ID"""
        for teacher in self.all_teachers:
            tid = teacher.get("id") or teacher.get("user_id")
            if tid == teacher_id:
                return f"{teacher.get('surname', '')} {teacher.get('name', '')}"
        return "Неизвестный учитель"

    def _get_room_number(self, room_id: int) -> str:
        """Получение номера кабинета по ID"""
        for room in self.rooms:
            if room.get("id") == room_id:
                return room.get("number", "Неизвестный")
        return "Неизвестный кабинет"

    def _on_accept(self) -> None:
        """Обработчик подтверждения"""
        subject_id = self.subject_combo.currentData()
        teacher_id = self.teacher_combo.currentData()
        room_id = self.room_combo.currentData()

        if not subject_id:
            QMessageBox.warning(self, "Ошибка", "Выберите предмет!")
            return
        if not teacher_id:
            QMessageBox.warning(self, "Ошибка", "Выберите учителя!")
            return
        if not room_id:
            QMessageBox.warning(self, "Ошибка", "Выберите кабинет!")
            return

        if self.conflict_label.isVisible():
            reply = QMessageBox.question(
                self, "Конфликт расписания",
                f"Обнаружены конфликты:\n\n{self.conflict_label.text()}\n\nВсе равно добавить урок?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return

        self.accept()

    def get_data(self) -> Dict:
        """Получение данных из формы"""
        lesson_num = self.lesson_number.currentData()
        times = self.lesson_times.get(lesson_num, ("08:30", "09:15"))
        return {
            "class_id": self.class_id,
            "subject_id": self.subject_combo.currentData(),
            "teacher_id": self.teacher_combo.currentData(),
            "classroom_id": self.room_combo.currentData(),
            "day_of_week": self.day_combo.currentIndex() + 1,
            "lesson_number": lesson_num,
            "start_time": times[0],
            "end_time": times[1]
        }


class DeputyMainWindow(BaseMainWindow):
    """Главное окно завуча"""

    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="deputy",
                 available_roles=None, email="", phone="", patronymic=""):
        if available_roles is None:
            available_roles = ["deputy"]
        super().__init__(user_id, user_name, user_surname, current_role,
                        available_roles, email, phone, patronymic)
        self.role_changed.connect(self._switch_role)

        self.teachers_list = []
        self.subjects_list = []
        self.rooms_list = []
        self.current_schedule_data = []
        self.selected_documents = {}
        self.teacher_subjects = {}

        self._create_pages()
        self._load_all_data()

    def _switch_role(self, new_role: str) -> None:
        """Переключение роли"""
        print(f"DeputyMainWindow: смена роли на {new_role}")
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
            ("Пропускная система", 0), ("Расписание", 1), ("Классы", 2),
            ("Отчеты и документы", 3), ("Питание", 4), ("Настройки", 5),
            ("Уведомления", 6), ("Мой профиль", 7)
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
        return side_menu

    def _create_pages(self) -> None:
        """Создание всех страниц"""
        self.pages = {
            0: self._create_attendance_page(),
            1: self._create_schedule_page(),
            2: self._create_classes_page(),
            3: self._create_reports_page(),
            4: self._create_meal_page(),
            5: self._create_settings_page(),
            6: self._create_notifications_page(),
            7: self.create_profile_page(),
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

            if index == 1:
                self._load_schedule()
            elif index == 2:
                self._load_classes_table()
            elif index == 3:
                self._load_progress_report()
                self._load_attendance_report()
                self._load_documents_list()

    def _load_all_data(self) -> None:
        """Загрузка всех справочных данных"""
        self._load_teachers_list()
        self._load_subjects_list()
        self._load_rooms_list()
        self._load_teacher_subjects()

    def _load_teachers_list(self) -> None:
        """Загрузка списка учителей"""
        users = api_client.get_users()
        self.teachers_list = []
        for u in users:
            if "teacher" in u.get("roles", []):
                self.teachers_list.append({
                    "id": u.get("id"),
                    "user_id": u.get("id"),
                    "surname": u.get("surname", ""),
                    "name": u.get("name", ""),
                    "patronymic": u.get("patronymic", ""),
                })
        print(f"Loaded teachers: {len(self.teachers_list)}")

    def _load_subjects_list(self) -> None:
        """Загрузка списка предметов"""
        self.subjects_list = api_client.get_subjects()
        print(f"Loaded subjects: {len(self.subjects_list)}")

    def _load_rooms_list(self) -> None:
        """Загрузка списка кабинетов"""
        self.rooms_list = api_client.get_rooms()
        print(f"Loaded rooms: {len(self.rooms_list)}")

    def _load_teacher_subjects(self) -> None:
        """Загрузка соответствия учителей и предметов"""
        self.teacher_subjects = {}
        for teacher in self.teachers_list:
            teacher_id = teacher.get("id") or teacher.get("user_id")
            if teacher_id:
                try:
                    subjects = api_client.get_teacher_subjects(teacher_id)
                    self.teacher_subjects[teacher_id] = subjects
                except Exception as e:
                    print(f"Load teacher subjects error for {teacher.get('surname')}: {e}")
                    self.teacher_subjects[teacher_id] = []

    def _load_classes_to_combo(self, combo: QComboBox) -> None:
        """Загрузка классов в выпадающий список"""
        classes = api_client.get_classes_list()
        combo.clear()
        for cls in classes:
            combo.addItem(cls.get("name", f"Класс {cls['id']}"), cls["id"])

    # ==================== 0. ПРОПУСКНАЯ СИСТЕМА ====================

    def _create_attendance_page(self) -> QWidget:
        """Страница пропускной системы"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Пропускная система")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        qr_group = QGroupBox("Мой QR-код для входа в школу")
        qr_group.setStyleSheet(self._group_style())
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.generate_qr_btn = QPushButton("Сгенерировать QR-код")
        self.generate_qr_btn.setFixedSize(250, 45)
        self.generate_qr_btn.setStyleSheet(self._button_style("success"))
        self.generate_qr_btn.clicked.connect(self._generate_qr)
        qr_layout.addWidget(self.generate_qr_btn)

        self.qr_label = QLabel()
        self.qr_label.setFixedSize(200, 200)
        self.qr_label.setStyleSheet("border: 1px solid #E5E9F0; border-radius: 12px; background-color: #F8F9FA;")
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setText("QR-код будет здесь")
        qr_layout.addWidget(self.qr_label)

        info_label = QLabel("QR-код действителен 10 минут. Покажите его охраннику для прохода.")
        info_label.setStyleSheet("font-size: 12px; color: #6C7A8A;")
        qr_layout.addWidget(info_label)

        layout.addWidget(qr_group)
        layout.addStretch()
        return page

    def _generate_qr(self) -> None:
        """Генерация QR-кода"""
        try:
            self.qr_label.setText("Генерация...")
            QApplication.processEvents()
            qr_result = api_client.generate_qr("attendance")
            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio)
                self.qr_label.setPixmap(scaled)
                self.qr_label.setText("")
                QMessageBox.information(self, "Успех", "QR-код сгенерирован!")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 1. РАСПИСАНИЕ ====================

    def _create_schedule_page(self) -> QWidget:
        """Страница управления расписанием"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Управление расписанием")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)
        filter_layout.addWidget(QLabel("Класс:"))
        self.class_combo = QComboBox()
        self.class_combo.setMinimumWidth(150)
        self._load_classes_to_combo(self.class_combo)
        self.class_combo.currentIndexChanged.connect(self._load_schedule)
        filter_layout.addWidget(self.class_combo)

        filter_layout.addWidget(QLabel("День:"))
        self.day_combo = QComboBox()
        self.day_combo.addItems(["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"])
        self.day_combo.setCurrentIndex(datetime.now().weekday())
        self.day_combo.currentIndexChanged.connect(self._load_schedule)
        filter_layout.addWidget(self.day_combo)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_schedule)
        filter_layout.addWidget(refresh_btn)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.schedule_table = QTableWidget()
        self.schedule_table.setColumnCount(6)
        self.schedule_table.setHorizontalHeaderLabels(["ID", "№ урока", "Время", "Предмет", "Учитель", "Кабинет"])
        self.schedule_table.setStyleSheet(self._table_style())
        self.schedule_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.schedule_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.schedule_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.schedule_table.setMinimumHeight(400)
        layout.addWidget(self.schedule_table)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(10)

        add_btn = QPushButton("Добавить урок")
        add_btn.setStyleSheet(self._button_style("success"))
        add_btn.clicked.connect(self._add_lesson)
        actions_layout.addWidget(add_btn)

        edit_btn = QPushButton("Редактировать")
        edit_btn.setStyleSheet(self._button_style("primary"))
        edit_btn.clicked.connect(self._edit_lesson)
        actions_layout.addWidget(edit_btn)

        delete_btn = QPushButton("Удалить")
        delete_btn.setStyleSheet(self._button_style("danger"))
        delete_btn.clicked.connect(self._delete_lesson)
        actions_layout.addWidget(delete_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        return page

    def _load_schedule(self) -> None:
        """Загрузка расписания для выбранного класса и дня"""
        class_id = self.class_combo.currentData()
        day_index = self.day_combo.currentIndex()
        day_of_week = day_index + 1

        self.schedule_table.clearContents()

        if not class_id:
            self.schedule_table.setRowCount(1)
            self.schedule_table.setItem(0, 0, QTableWidgetItem(""))
            self.schedule_table.setItem(0, 1, QTableWidgetItem(""))
            self.schedule_table.setItem(0, 2, QTableWidgetItem("Выберите класс"))
            return

        try:
            schedule = api_client.get_schedule(class_id=class_id, day_of_week=day_of_week)

            subjects_dict = self._get_subjects_dict()
            teachers_dict = self._get_teachers_dict()
            rooms_dict = self._get_rooms_dict()

            if not schedule:
                self.schedule_table.setRowCount(1)
                for col in range(6):
                    self.schedule_table.setItem(0, col, QTableWidgetItem(""))
                self.schedule_table.setItem(0, 2, QTableWidgetItem("Нет уроков на этот день"))
                self.current_schedule_data = []
            else:
                self.schedule_table.setRowCount(len(schedule))
                self.current_schedule_data = schedule

                for i, lesson in enumerate(schedule):
                    self.schedule_table.setItem(i, 0, QTableWidgetItem(str(lesson.get("id", ""))))
                    self.schedule_table.setItem(i, 1, QTableWidgetItem(str(lesson.get("lesson_number", i + 1))))

                    start = lesson.get("start_time", "")[:5] if lesson.get("start_time") else ""
                    end = lesson.get("end_time", "")[:5] if lesson.get("end_time") else ""
                    self.schedule_table.setItem(i, 2, QTableWidgetItem(f"{start} - {end}" if start else "-"))

                    subject_id = lesson.get("subject_id")
                    subject_name = subjects_dict.get(subject_id, f"Предмет {subject_id}" if subject_id else "-")
                    self.schedule_table.setItem(i, 3, QTableWidgetItem(subject_name))

                    teacher_id = lesson.get("teacher_id")
                    teacher_name = teachers_dict.get(teacher_id, f"Учитель {teacher_id}" if teacher_id else "-")
                    self.schedule_table.setItem(i, 4, QTableWidgetItem(teacher_name))

                    room_id = lesson.get("classroom_id")
                    room_name = rooms_dict.get(room_id, f"Каб. {room_id}" if room_id else "-")
                    self.schedule_table.setItem(i, 5, QTableWidgetItem(room_name))

            self.schedule_table.resizeColumnsToContents()

        except Exception as e:
            print(f"Load schedule error: {e}")
            self.schedule_table.setRowCount(1)
            self.schedule_table.setItem(0, 2, QTableWidgetItem(f"Ошибка: {str(e)[:50]}"))

    def _get_subjects_dict(self) -> Dict[int, str]:
        """Получение словаря предметов {id: name}"""
        subjects_dict = {}
        try:
            subjects = api_client.get_subjects()
            for s in subjects:
                subjects_dict[s.get("id")] = s.get("name", "")
        except Exception as e:
            print(f"Get subjects dict error: {e}")
        return subjects_dict

    def _get_teachers_dict(self) -> Dict[int, str]:
        """Получить словарь учителей {user_id: full_name} с инициалами"""
        teachers_dict = {}
        try:
            users = api_client.get_users()
            for u in users:
                if "teacher" in u.get("roles", []):
                    user_id = u.get("id")
                    surname = u.get("surname", "")
                    name = u.get("name", "")
                    patronymic = u.get("patronymic", "")

                    # Формат: Иванова М.П.
                    name_initial = name[0] + "." if name else ""
                    patronymic_initial = patronymic[0] + "." if patronymic else ""

                    if name_initial and patronymic_initial:
                        full_name = f"{surname} {name_initial}{patronymic_initial}"
                    elif name_initial:
                        full_name = f"{surname} {name_initial}"
                    else:
                        full_name = surname

                    teachers_dict[user_id] = full_name if full_name else f"Учитель {user_id}"
        except Exception as e:
            print(f"Get teachers dict error: {e}")
        return teachers_dict

    def _get_rooms_dict(self) -> Dict[int, str]:
        """Получение словаря кабинетов {id: number}"""
        rooms_dict = {}
        try:
            rooms = api_client.get_rooms()
            for r in rooms:
                rooms_dict[r.get("id")] = r.get("number", "")
        except Exception as e:
            print(f"Get rooms dict error: {e}")
        return rooms_dict

    def _add_lesson(self) -> None:
        """Добавление урока"""
        class_id = self.class_combo.currentData()
        if not class_id:
            QMessageBox.warning(self, "Ошибка", "Выберите класс")
            return

        dialog = AddLessonDialog(class_id, self.class_combo.currentText(),
                                 self.subjects_list, self.teachers_list, self.rooms_list, self)
        if dialog.exec():
            data = dialog.get_data()
            try:
                result = api_client.create_schedule(data)
                if result:
                    QMessageBox.information(self, "Успех", "Урок добавлен!")
                    QTimer.singleShot(100, self._load_schedule)
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось добавить урок")
            except Exception as e:
                error_msg = str(e)
                if "конфликт" in error_msg.lower() or "conflict" in error_msg.lower():
                    QMessageBox.warning(self, "Конфликт расписания", f"Невозможно добавить урок!\n\n{error_msg}")
                else:
                    QMessageBox.critical(self, "Ошибка", f"Ошибка: {error_msg}")

    def _edit_lesson(self) -> None:
        """Редактирование урока"""
        selected = self.schedule_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите урок")
            return

        lesson_id = self.schedule_table.item(selected, 0).text()
        if not lesson_id:
            return

        lesson_id = int(lesson_id)
        lesson = next((l for l in self.current_schedule_data if l.get("id") == lesson_id), None)

        if not lesson:
            QMessageBox.warning(self, "Ошибка", "Урок не найден")
            return

        class_id = self.class_combo.currentData()
        class_name = self.class_combo.currentText()

        dialog = AddLessonDialog(class_id, class_name, self.subjects_list, self.teachers_list, self.rooms_list, self)
        dialog.setWindowTitle(f"Редактирование урока - {class_name}")

        for i in range(dialog.subject_combo.count()):
            if dialog.subject_combo.itemData(i) == lesson.get("subject_id"):
                dialog.subject_combo.setCurrentIndex(i)
                break
        for i in range(dialog.teacher_combo.count()):
            if dialog.teacher_combo.itemData(i) == lesson.get("teacher_id"):
                dialog.teacher_combo.setCurrentIndex(i)
                break
        for i in range(dialog.room_combo.count()):
            if dialog.room_combo.itemData(i) == lesson.get("classroom_id"):
                dialog.room_combo.setCurrentIndex(i)
                break
        dialog.day_combo.setCurrentIndex(lesson.get("day_of_week", 1) - 1)
        for i in range(dialog.lesson_number.count()):
            if dialog.lesson_number.itemData(i) == lesson.get("lesson_number"):
                dialog.lesson_number.setCurrentIndex(i)
                break

        if dialog.exec():
            data = dialog.get_data()
            try:
                result = api_client.update_schedule(lesson_id, data)
                if result:
                    QMessageBox.information(self, "Успех", "Урок обновлен!")
                    self._load_schedule()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось обновить урок")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _delete_lesson(self) -> None:
        """Удаление урока"""
        selected = self.schedule_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите урок")
            return

        lesson_id = self.schedule_table.item(selected, 0).text()
        if not lesson_id:
            return

        subject = self.schedule_table.item(selected, 3).text()
        reply = QMessageBox.question(self, "Подтверждение", f"Удалить урок '{subject}'?",
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if api_client.delete_schedule(int(lesson_id)):
                    QMessageBox.information(self, "Успех", "Урок удален!")
                    self._load_schedule()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось удалить урок")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 2. КЛАССЫ ====================

    def _create_classes_page(self) -> QWidget:
        """Страница управления классами"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Управление классами")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(10)

        add_btn = QPushButton("Добавить класс")
        add_btn.setFixedSize(150, 40)
        add_btn.setStyleSheet(self._button_style("success"))
        add_btn.clicked.connect(self._add_class)
        actions_layout.addWidget(add_btn)

        edit_btn = QPushButton("Редактировать")
        edit_btn.setFixedSize(150, 40)
        edit_btn.setStyleSheet(self._button_style("primary"))
        edit_btn.clicked.connect(self._edit_class)
        actions_layout.addWidget(edit_btn)

        # НОВАЯ КНОПКА УДАЛЕНИЯ
        delete_btn = QPushButton("Удалить класс")
        delete_btn.setFixedSize(150, 40)
        delete_btn.setStyleSheet(self._button_style("danger"))
        delete_btn.clicked.connect(self._delete_class)
        actions_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(120, 40)
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_classes_table)
        actions_layout.addWidget(refresh_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        self.classes_table = QTableWidget()
        self.classes_table.setColumnCount(6)
        self.classes_table.setHorizontalHeaderLabels(
            ["ID", "Название", "Параллель", "Кл. руководитель", "Учеников", "Кабинет"])
        self.classes_table.setStyleSheet(self._table_style())
        self.classes_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.classes_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.classes_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.classes_table.setMinimumHeight(400)
        layout.addWidget(self.classes_table)

        self._load_classes_table()
        return page

    def _load_classes_table(self) -> None:
        """Загрузка таблицы классов"""
        try:
            classes = api_client.get_classes_list()
            teachers_dict = self._get_teachers_dict()

            self.classes_table.setRowCount(len(classes))
            for i, cls in enumerate(classes):
                self.classes_table.setItem(i, 0, QTableWidgetItem(str(cls.get("id", ""))))
                self.classes_table.setItem(i, 1, QTableWidgetItem(cls.get("name", "-")))
                self.classes_table.setItem(i, 2, QTableWidgetItem(str(cls.get("grade_level", "-"))))

                teacher_id = cls.get("class_teacher_id") or cls.get("teacher_id")
                teacher_name = teachers_dict.get(teacher_id, "-")
                self.classes_table.setItem(i, 3, QTableWidgetItem(teacher_name))

                self.classes_table.setItem(i, 4, QTableWidgetItem(str(cls.get("students_count", 0))))
                self.classes_table.setItem(i, 5, QTableWidgetItem(cls.get("classroom", "-")))

            self.classes_table.resizeColumnsToContents()

            # Обновляем комбобокс классов
            if hasattr(self, 'class_combo'):
                self._load_classes_to_combo(self.class_combo)

        except Exception as e:
            print(f"Load classes error: {e}")

    def _add_class(self) -> None:
        """Добавление класса"""
        if not self.teachers_list:
            self._load_teachers_list()
        dialog = AddClassDialog(self.teachers_list, self)
        if dialog.exec():
            data = dialog.get_data()
            if not data["name"]:
                QMessageBox.warning(self, "Ошибка", "Введите название класса")
                return
            try:
                result = api_client.create_class(data)
                if result:
                    QMessageBox.information(self, "Успех", f"Класс {data['name']} добавлен!")
                    self._load_classes_table()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось добавить класс")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _edit_class(self) -> None:
        """Редактирование класса"""
        selected = self.classes_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите класс")
            return

        class_id = int(self.classes_table.item(selected, 0).text())
        classes = api_client.get_classes_list()
        class_data = next((c for c in classes if c.get("id") == class_id), None)

        if not class_data:
            QMessageBox.warning(self, "Ошибка", "Класс не найден")
            return

        if not self.teachers_list:
            self._load_teachers_list()

        dialog = EditClassDialog(class_data, self.teachers_list, self)
        if dialog.exec():
            data = dialog.get_data()
            if not data["name"]:
                QMessageBox.warning(self, "Ошибка", "Введите название класса")
                return
            try:
                update_data = {
                    "name": data["name"],
                    "grade_level": data["grade_level"],
                    "letter": data["letter"],
                    "class_teacher_id": data["class_teacher_id"],
                    "classroom": data["classroom"]
                }
                result = api_client.update_class(class_id, update_data)
                if result:
                    QMessageBox.information(self, "Успех", f"Класс {data['name']} обновлен!")
                    self._load_classes_table()
                    self._load_schedule()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось обновить класс")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _delete_class(self) -> None:
        """Удаление выбранного класса"""
        selected = self.classes_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите класс для удаления!")
            return

        class_id = int(self.classes_table.item(selected, 0).text())
        class_name = self.classes_table.item(selected, 1).text()
        students_count = int(self.classes_table.item(selected, 4).text())

        # Проверка на наличие учеников
        warning_text = f"Удалить класс '{class_name}'?"
        if students_count > 0:
            warning_text = f"Удалить класс '{class_name}'?\n\nВ классе {students_count} учеников.\nОни будут откреплены от класса!\n\nЭто действие нельзя отменить!"

        reply = QMessageBox.question(
            self, "Подтверждение удаления",
            warning_text,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Вызов API для удаления класса
                if api_client.delete_class(class_id):
                    QMessageBox.information(self, "Успех", f"Класс '{class_name}' успешно удален!")
                    self._load_classes_table()  # Обновляем таблицу
                    # Обновляем список классов в комбобоксе расписания
                    if hasattr(self, 'class_combo'):
                        self._load_classes_to_combo(self.class_combo)
                else:
                    QMessageBox.warning(self, "Ошибка", f"Не удалось удалить класс '{class_name}'")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении класса: {str(e)}")

    # ==================== 3. ОТЧЕТЫ И ДОКУМЕНТЫ ====================

    def _create_reports_page(self) -> QWidget:
        """Страница отчетов и документов"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        title = QLabel("Отчеты и документы")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        progress_tab = self._create_progress_tab()
        tabs.addTab(progress_tab, "Успеваемость")

        attendance_tab = self._create_attendance_report_tab()
        tabs.addTab(attendance_tab, "Посещаемость")

        documents_tab = self._create_documents_tab()
        tabs.addTab(documents_tab, "Документы")

        layout.addWidget(tabs)
        return page

    def _create_progress_tab(self) -> QWidget:
        """Создание вкладки успеваемости"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Класс:"))
        self.report_class_combo = QComboBox()
        self._load_classes_to_combo(self.report_class_combo)
        self.report_class_combo.addItem("Все классы", "all")
        self.report_class_combo.currentIndexChanged.connect(self._load_progress_report)
        filter_layout.addWidget(self.report_class_combo)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.progress_table = QTableWidget()
        self.progress_table.setColumnCount(5)
        self.progress_table.setHorizontalHeaderLabels(["Ученик", "Средний балл", "Успеваемость", "Качество", "Оценок"])
        self.progress_table.setStyleSheet(self._table_style())
        self.progress_table.setMinimumHeight(300)
        layout.addWidget(self.progress_table)

        export_btn = QPushButton("Экспортировать (CSV)")
        export_btn.setStyleSheet(self._button_style("success"))
        export_btn.clicked.connect(lambda: self._export_report("progress"))
        layout.addWidget(export_btn, alignment=Qt.AlignmentFlag.AlignRight)

        return tab

    def _create_attendance_report_tab(self) -> QWidget:
        """Создание вкладки посещаемости"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Класс:"))
        self.att_class_combo = QComboBox()
        self._load_classes_to_combo(self.att_class_combo)
        self.att_class_combo.addItem("Все классы", "all")
        self.att_class_combo.currentIndexChanged.connect(self._load_attendance_report)
        filter_layout.addWidget(self.att_class_combo)

        filter_layout.addWidget(QLabel("Период:"))
        self.att_period_combo = QComboBox()
        self.att_period_combo.addItems(["Неделя", "Месяц", "Год"])
        self.att_period_combo.currentIndexChanged.connect(self._load_attendance_report)
        filter_layout.addWidget(self.att_period_combo)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.attendance_table = QTableWidget()
        self.attendance_table.setColumnCount(6)
        self.attendance_table.setHorizontalHeaderLabels(["Класс", "Присутствовали", "Отсутствовали", "Всего", "%", "Посещений"])
        self.attendance_table.setStyleSheet(self._table_style())
        self.attendance_table.setMinimumHeight(300)
        layout.addWidget(self.attendance_table)

        export_btn = QPushButton("Экспортировать (CSV)")
        export_btn.setStyleSheet(self._button_style("success"))
        export_btn.clicked.connect(lambda: self._export_report("attendance"))
        layout.addWidget(export_btn, alignment=Qt.AlignmentFlag.AlignRight)

        return tab

    def _create_documents_tab(self) -> QWidget:
        """Создание вкладки документов"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        btn_layout = QHBoxLayout()
        upload_btn = QPushButton("Загрузить")
        upload_btn.setStyleSheet(self._button_style("success"))
        upload_btn.clicked.connect(self._upload_document)
        btn_layout.addWidget(upload_btn)

        download_btn = QPushButton("Скачать выбранные")
        download_btn.setStyleSheet(self._button_style("primary"))
        download_btn.clicked.connect(self._download_selected)
        btn_layout.addWidget(download_btn)

        delete_btn = QPushButton("Удалить выбранные")
        delete_btn.setStyleSheet(self._button_style("danger"))
        delete_btn.clicked.connect(self._delete_selected)
        btn_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_documents_list)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.documents_table = QTableWidget()
        self.documents_table.setColumnCount(5)
        self.documents_table.setHorizontalHeaderLabels(["", "ID", "Название", "Тип", "Дата"])
        self.documents_table.setStyleSheet(self._table_style())
        self.documents_table.setMinimumHeight(350)
        self.documents_table.setColumnWidth(0, 35)
        self.documents_table.setColumnWidth(1, 45)
        self.documents_table.setColumnWidth(2, 320)
        self.documents_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.documents_table)

        return tab

    def _load_progress_report(self) -> None:
        """Загрузка отчета успеваемости"""
        try:
            class_id = self.report_class_combo.currentData()
            report = api_client.get_progress_report(None if class_id == "all" else class_id)
            self.progress_table.setRowCount(len(report))
            for i, s in enumerate(report):
                self.progress_table.setItem(i, 0, QTableWidgetItem(s.get("student_name", "-")))
                self.progress_table.setItem(i, 1, QTableWidgetItem(f"{s.get('avg_grade', 0):.2f}"))
                self.progress_table.setItem(i, 2, QTableWidgetItem(f"{s.get('success_rate', 0):.1f}%"))
                self.progress_table.setItem(i, 3, QTableWidgetItem(f"{s.get('quality_rate', 0):.1f}%"))
                self.progress_table.setItem(i, 4, QTableWidgetItem(str(s.get('grades_count', 0))))
            self.progress_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load progress report error: {e}")

    def _load_attendance_report(self) -> None:
        """Загрузка отчета посещаемости"""
        try:
            class_id = self.att_class_combo.currentData()
            period = self.att_period_combo.currentIndex()
            report = api_client.get_attendance_report(None if class_id == "all" else class_id, period)
            self.attendance_table.setRowCount(len(report))
            for i, c in enumerate(report):
                self.attendance_table.setItem(i, 0, QTableWidgetItem(c.get("class_name", "-")))
                self.attendance_table.setItem(i, 1, QTableWidgetItem(str(c.get("present", 0))))
                self.attendance_table.setItem(i, 2, QTableWidgetItem(str(c.get("absent", 0))))
                self.attendance_table.setItem(i, 3, QTableWidgetItem(str(c.get("total", 0))))

                percent = c.get("attendance_percent", 0)
                p_item = QTableWidgetItem(f"{percent:.1f}%")
                if percent >= 90:
                    p_item.setForeground(QColor("#28A745"))
                elif percent >= 70:
                    p_item.setForeground(QColor("#FFA500"))
                else:
                    p_item.setForeground(QColor("#DC3545"))
                self.attendance_table.setItem(i, 4, p_item)
                self.attendance_table.setItem(i, 5, QTableWidgetItem(str(c.get("total_visits", 0))))
            self.attendance_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load attendance report error: {e}")

    def _load_documents_list(self) -> None:
        """Загрузка списка документов"""
        try:
            docs = api_client.get_documents()
            self.documents_table.setRowCount(len(docs))
            self.selected_documents = {}
            for i, doc in enumerate(docs):
                cb = QCheckBox()
                cb.stateChanged.connect(lambda state, r=i: self._on_checkbox_changed(r, state))
                self.documents_table.setCellWidget(i, 0, cb)
                self.documents_table.setItem(i, 1, QTableWidgetItem(str(doc.get("id", ""))))
                self.documents_table.setItem(i, 2, QTableWidgetItem(doc.get("original_filename", "-")))
                self.documents_table.setItem(i, 3, QTableWidgetItem(doc.get("file_type", "-")))
                date_str = doc.get("created_at", "")[:10]
                self.documents_table.setItem(i, 4, QTableWidgetItem(date_str))
                self.selected_documents[i] = {"id": doc.get("id"), "selected": False}
        except Exception as e:
            print(f"Load documents error: {e}")

    def _on_checkbox_changed(self, row: int, state: int) -> None:
        """Обработчик изменения состояния чекбокса"""
        if row in self.selected_documents:
            self.selected_documents[row]["selected"] = (state == Qt.CheckState.Checked.value)

    def _get_selected_ids(self) -> List[int]:
        """Получение списка ID выбранных документов"""
        return [d["id"] for d in self.selected_documents.values() if d.get("selected")]

    def _download_selected(self) -> None:
        """Скачивание выбранных документов"""
        ids = self._get_selected_ids()
        if not ids:
            QMessageBox.warning(self, "Ошибка", "Выберите документы")
            return
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку")
        if not folder:
            return
        success = 0
        for doc_id in ids:
            if api_client.download_document(doc_id):
                success += 1
        QMessageBox.information(self, "Результат", f"Скачано: {success} из {len(ids)}")

    def _delete_selected(self) -> None:
        """Удаление выбранных документов"""
        ids = self._get_selected_ids()
        if not ids:
            QMessageBox.warning(self, "Ошибка", "Выберите документы")
            return
        reply = QMessageBox.question(self, "Подтверждение", f"Удалить {len(ids)} документов?",
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            success = 0
            for doc_id in ids:
                if api_client.delete_document(doc_id):
                    success += 1
            QMessageBox.information(self, "Результат", f"Удалено: {success} из {len(ids)}")
            self._load_documents_list()

    def _upload_document(self) -> None:
        """Загрузка документа"""
        path, _ = QFileDialog.getOpenFileName(self, "Выберите файл")
        if not path:
            return
        desc, ok = QInputDialog.getText(self, "Описание", "Введите описание:")
        if not ok:
            desc = ""
        try:
            result = api_client.upload_document(path, desc)
            if result:
                QMessageBox.information(self, "Успех", "Файл загружен!")
                self._load_documents_list()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось загрузить")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _export_report(self, report_type: str) -> None:
        """Экспорт отчета в CSV"""
        try:
            date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            if report_type == "progress":
                path, _ = QFileDialog.getSaveFileName(self, "Сохранить отчет", f"progress_{date_str}.csv", "CSV (*.csv)")
                if path:
                    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
                        writer = csv.writer(f)
                        writer.writerow(["Ученик", "Средний балл", "Успеваемость", "Качество", "Оценок"])
                        for r in range(self.progress_table.rowCount()):
                            writer.writerow([self.progress_table.item(r, c).text() for c in range(5)])
                    QMessageBox.information(self, "Успех", f"Отчет сохранен в {path}")
            elif report_type == "attendance":
                path, _ = QFileDialog.getSaveFileName(self, "Сохранить отчет", f"attendance_{date_str}.csv", "CSV (*.csv)")
                if path:
                    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
                        writer = csv.writer(f)
                        writer.writerow(["Класс", "Присутствовали", "Отсутствовали", "Всего", "%", "Посещений"])
                        for r in range(self.attendance_table.rowCount()):
                            writer.writerow([self.attendance_table.item(r, c).text() for c in range(6)])
                    QMessageBox.information(self, "Успех", f"Отчет сохранен в {path}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 4. ПИТАНИЕ ====================

    def _create_meal_page(self) -> QWidget:
        """Страница питания"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Питание")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        meal_widget = MealWidget(self.user_id, self)
        layout.addWidget(meal_widget)
        return page

    # ==================== 5. НАСТРОЙКИ ====================

    def _create_settings_page(self) -> QWidget:
        """Страница настроек"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Настройки")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        settings_widget = SettingsWidget(self)
        layout.addWidget(settings_widget)
        return page

    # ==================== 6. УВЕДОМЛЕНИЯ ====================

    def _create_notifications_page(self) -> QWidget:
        """Страница уведомлений"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        notifications_widget = NotificationsWidget(self.user_id, self)
        layout.addWidget(notifications_widget)
        return page

    # ==================== СТИЛИ ====================

    def _group_style(self) -> str:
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
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """

    def _table_style(self) -> str:
        return """
            QTableWidget {
                background-color: white;
                border: 1px solid #E5E9F0;
                border-radius: 12px;
                gridline-color: #E5E9F0;
                font-family: 'Anonymous Pro';
                font-size: 13px;
                alternate-background-color: #F8F9FA;
            }
            QTableWidget::item { padding: 10px; }
            QHeaderView::section {
                background-color: #F8F9FA;
                font-weight: 600;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #E5E9F0;
            }
        """

    def _tab_style(self) -> str:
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

    def _button_style(self, level: str = "primary") -> str:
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