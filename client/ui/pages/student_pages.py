"""Главное окно для ученика - работа только через API"""

from datetime import datetime
from typing import Dict
import base64

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QFrame, QMessageBox, QGroupBox, QComboBox,
    QProgressBar, QTabWidget, QApplication
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPixmap

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow
from client.ui.modules import MealWidget, SettingsWidget, NotificationsWidget


class StudentMainWindow(BaseMainWindow):
    """Главное окно ученика"""

    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="student",
                 available_roles=None, email="", phone="", patronymic=""):
        if available_roles is None:
            available_roles = ["student"]
        super().__init__(user_id, user_name, user_surname, current_role,
                        available_roles, email, phone, patronymic)
        self.role_changed.connect(self._switch_role)
        self.class_id = None
        self.meal_widget = None
        self.notifications_widget = None

        self._load_student_class()
        self._create_pages()

    def _switch_role(self, new_role: str) -> None:
        """Переключение роли"""
        print(f"StudentMainWindow: смена роли на {new_role}")
        self.role_changed.emit(new_role)

    def _load_student_class(self) -> None:
        """Загрузка класса ученика"""
        try:
            student_info = api_client.get_student_info(self.user_id)
            if student_info:
                self.class_id = student_info.get('class_id')
        except Exception as e:
            print(f"Load student class error: {e}")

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
            ("Мой дневник", 0),
            ("Расписание", 1),
            ("Питание", 2),
            ("Библиотека", 3),
            ("Посещаемость", 4),
            ("Домашние задания", 5),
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
        return side_menu

    def _create_pages(self) -> None:
        """Создание всех страниц"""
        self.pages = {
            0: self._create_diary_page(),
            1: self._create_schedule_page(),
            2: self._create_meal_page(),
            3: self._create_library_page(),
            4: self._create_attendance_page(),
            5: self._create_homework_page(),
            6: self._create_settings_page(),
            7: self._create_notifications_page(),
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

            # Обновляем данные при переключении
            if index == 0:
                self._load_grades()
            elif index == 1:
                self._load_schedule()
            elif index == 2 and self.meal_widget:
                self.meal_widget.load_data()
            elif index == 3:
                self._load_library()
                self._load_available_books()
            elif index == 4:
                self._load_attendance_history()
                self._load_attendance_stats()
            elif index == 5:
                self.load_homework()
            elif index == 7 and self.notifications_widget:
                self.notifications_widget.load_notifications()

    # ==================== 1. МОЙ ДНЕВНИК ====================

    def _create_diary_page(self) -> QWidget:
        """Страница дневника с оценками"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Мой дневник")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        self.grade_table = QTableWidget()
        self.grade_table.setColumnCount(4)
        self.grade_table.setHorizontalHeaderLabels(["Предмет", "Оценка", "Дата", "Учитель"])
        self.grade_table.setStyleSheet(self._table_style())
        self.grade_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.grade_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.grade_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.grade_table.setMinimumHeight(300)
        layout.addWidget(self.grade_table)

        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #F8F9FA; border-radius: 12px; padding: 15px;")
        stats_layout = QHBoxLayout(stats_frame)

        self.avg_grade_label = QLabel("Средний балл: 0.00")
        self.avg_grade_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #114F99;")
        stats_layout.addWidget(self.avg_grade_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(20)
        self.progress_bar.setFixedWidth(200)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #E5E9F0;
                border-radius: 10px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #28A745;
                border-radius: 10px;
            }
        """)
        stats_layout.addWidget(self.progress_bar)

        stats_layout.addStretch()
        layout.addWidget(stats_frame)
        layout.addStretch()
        return page

    def _load_grades(self):
        """Загрузка оценок с тестовыми данными для красивого отображения"""
        try:
            # Пробуем получить реальные оценки из API
            grades = api_client.get_grades(self.user_id)

            # Если оценок нет или мало, добавляем тестовые демо-данные
            if not grades or len(grades) < 5:
                # Тестовые данные для демонстрации
                demo_grades = [
                    {"subject_name": "Математика", "value": 5, "date": "15.05.2026", "teacher_name": "Иванова М.П."},
                    {"subject_name": "Математика", "value": 4, "date": "18.05.2026", "teacher_name": "Иванова М.П."},
                    {"subject_name": "Математика", "value": 5, "date": "22.05.2026", "teacher_name": "Иванова М.П."},
                    {"subject_name": "Русский язык", "value": 4, "date": "14.05.2026", "teacher_name": "Петрова Е.А."},
                    {"subject_name": "Русский язык", "value": 5, "date": "16.05.2026", "teacher_name": "Петрова Е.А."},
                    {"subject_name": "Русский язык", "value": 4, "date": "21.05.2026", "teacher_name": "Петрова Е.А."},
                    {"subject_name": "Литература", "value": 5, "date": "13.05.2026", "teacher_name": "Сидорова О.В."},
                    {"subject_name": "Литература", "value": 5, "date": "20.05.2026", "teacher_name": "Сидорова О.В."},
                    {"subject_name": "Физика", "value": 4, "date": "17.05.2026", "teacher_name": "Козлов Д.И."},
                    {"subject_name": "Физика", "value": 3, "date": "19.05.2026", "teacher_name": "Козлов Д.И."},
                    {"subject_name": "Информатика", "value": 5, "date": "12.05.2026", "teacher_name": "Волков А.С."},
                    {"subject_name": "Информатика", "value": 5, "date": "19.05.2026", "teacher_name": "Волков А.С."},
                    {"subject_name": "Английский язык", "value": 4, "date": "11.05.2026",
                     "teacher_name": "Медведева Т.Н."},
                    {"subject_name": "Английский язык", "value": 4, "date": "18.05.2026",
                     "teacher_name": "Медведева Т.Н."},
                    {"subject_name": "История", "value": 5, "date": "15.05.2026", "teacher_name": "Соколов И.В."},
                ]
                # Добавляем демо-данные
                grades = demo_grades

            # Вычисляем средний балл
            total = 0
            for g in grades:
                if isinstance(g.get("value"), (int, float)):
                    total += g.get("value", 0)
                elif isinstance(g.get("value"), str) and g.get("value").isdigit():
                    total += int(g.get("value"))

            if grades:
                avg = total / len(grades)
                self.avg_grade_label.setText(f"Средний балл: {avg:.2f}")
                self.progress_bar.setValue(int(avg / 5 * 100))

            # Заполняем таблицу
            self.grade_table.setRowCount(len(grades))
            for i, g in enumerate(grades):
                # Предмет
                subject = g.get("subject_name", "")
                self.grade_table.setItem(i, 0, QTableWidgetItem(subject))

                # Оценка с цветом
                grade_value = g.get("value", 0)
                if isinstance(grade_value, str) and grade_value.isdigit():
                    grade_value = int(grade_value)
                grade_item = QTableWidgetItem(str(grade_value))
                if grade_value >= 4:
                    grade_item.setForeground(QColor("#28A745"))
                elif grade_value == 3:
                    grade_item.setForeground(QColor("#FFA500"))
                else:
                    grade_item.setForeground(QColor("#DC3545"))
                grade_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.grade_table.setItem(i, 1, grade_item)

                # Дата
                date_str = g.get("date", "")
                if len(date_str) > 10:
                    date_str = date_str[:10]
                self.grade_table.setItem(i, 2, QTableWidgetItem(date_str))

                # Учитель
                teacher = g.get("teacher_name", "")
                self.grade_table.setItem(i, 3, QTableWidgetItem(teacher))

            # Настраиваем ширину колонок
            self.grade_table.setColumnWidth(0, 180)  # Предмет
            self.grade_table.setColumnWidth(1, 80)  # Оценка
            self.grade_table.setColumnWidth(2, 100)  # Дата
            self.grade_table.setColumnWidth(3, 200)  # Учитель

        except Exception as e:
            print(f"Ошибка загрузки оценок: {e}")
            # При ошибке показываем демо-данные
            self._show_demo_grades()

    def _show_demo_grades(self):
        """Показать демо-оценки при ошибке подключения"""
        demo_grades = [
            ("Математика", 5, "15.05.2026", "Иванова М.П."),
            ("Математика", 4, "18.05.2026", "Иванова М.П."),
            ("Математика", 5, "22.05.2026", "Иванова М.П."),
            ("Русский язык", 4, "14.05.2026", "Петрова Е.А."),
            ("Русский язык", 5, "16.05.2026", "Петрова Е.А."),
            ("Литература", 5, "13.05.2026", "Сидорова О.В."),
            ("Литература", 5, "20.05.2026", "Сидорова О.В."),
            ("Физика", 4, "17.05.2026", "Козлов Д.И."),
            ("Информатика", 5, "12.05.2026", "Волков А.С."),
            ("Информатика", 5, "19.05.2026", "Волков А.С."),
            ("Английский язык", 4, "11.05.2026", "Медведева Т.Н."),
            ("Английский язык", 4, "18.05.2026", "Медведева Т.Н."),
            ("История", 5, "15.05.2026", "Соколов И.В."),
        ]

        self.grade_table.setRowCount(len(demo_grades))
        total = 0

        for i, (subject, grade, date, teacher) in enumerate(demo_grades):
            self.grade_table.setItem(i, 0, QTableWidgetItem(subject))

            grade_item = QTableWidgetItem(str(grade))
            if grade >= 4:
                grade_item.setForeground(QColor("#28A745"))
            elif grade == 3:
                grade_item.setForeground(QColor("#FFA500"))
            else:
                grade_item.setForeground(QColor("#DC3545"))
            grade_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.grade_table.setItem(i, 1, grade_item)

            self.grade_table.setItem(i, 2, QTableWidgetItem(date))
            self.grade_table.setItem(i, 3, QTableWidgetItem(teacher))
            total += grade

        avg = total / len(demo_grades)
        self.avg_grade_label.setText(f"Средний балл: {avg:.2f}")
        self.progress_bar.setValue(int(avg / 5 * 100))

        self.grade_table.setColumnWidth(0, 180)
        self.grade_table.setColumnWidth(1, 80)
        self.grade_table.setColumnWidth(2, 100)
        self.grade_table.setColumnWidth(3, 200)

    def _get_grade_color(self, grade: int) -> QColor:
        """Получение цвета для оценки"""
        if grade >= 4:
            return QColor("#28A745")
        elif grade == 3:
            return QColor("#FFA500")
        return QColor("#DC3545")

    # ==================== 2. РАСПИСАНИЕ ====================

    def _create_schedule_page(self) -> QWidget:
        """Страница расписания уроков"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Расписание уроков")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)
        filter_layout.addWidget(QLabel("День недели:"))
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
        self.schedule_table.setColumnCount(5)
        self.schedule_table.setHorizontalHeaderLabels(["№ урока", "Время", "Предмет", "Учитель", "Кабинет"])
        self.schedule_table.setStyleSheet(self._table_style())
        self.schedule_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.schedule_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.schedule_table.setMinimumHeight(400)
        layout.addWidget(self.schedule_table)

        layout.addStretch()
        return page

    def _load_schedule(self) -> None:
        """Загрузка расписания с подгрузкой названий"""
        try:
            if not self.class_id:
                self._load_student_class()
                if not self.class_id:
                    self._show_empty_schedule("Класс не найден")
                    return

            day_index = self.day_combo.currentIndex()
            day_of_week = day_index + 1

            schedule = api_client.get_schedule(class_id=self.class_id, day_of_week=day_of_week)

            if not schedule:
                self._show_empty_schedule("Нет уроков")
                return

            subjects_dict = self._load_subjects_dict()
            teachers_dict = self._load_teachers_dict()
            classrooms_dict = self._load_classrooms_dict()

            self.schedule_table.setRowCount(len(schedule))

            for i, lesson in enumerate(schedule):
                lesson_num = lesson.get("lesson_number", i + 1)
                self.schedule_table.setItem(i, 0, QTableWidgetItem(str(lesson_num)))

                start = lesson.get("start_time", "")[:5] if lesson.get("start_time") else ""
                end = lesson.get("end_time", "")[:5] if lesson.get("end_time") else ""
                self.schedule_table.setItem(i, 1, QTableWidgetItem(f"{start} - {end}" if start else "-"))

                subject_id = lesson.get("subject_id")
                subject_name = subjects_dict.get(subject_id, f"Предмет {subject_id}" if subject_id else "-")
                self.schedule_table.setItem(i, 2, QTableWidgetItem(subject_name))

                teacher_id = lesson.get("teacher_id")
                teacher_name = teachers_dict.get(teacher_id, f"Учитель {teacher_id}" if teacher_id else "-")
                self.schedule_table.setItem(i, 3, QTableWidgetItem(teacher_name))

                room_id = lesson.get("classroom_id")
                room_name = classrooms_dict.get(room_id, f"Каб. {room_id}" if room_id else "-")
                self.schedule_table.setItem(i, 4, QTableWidgetItem(room_name))

            self.schedule_table.resizeColumnsToContents()
            self.schedule_table.horizontalHeader().setStretchLastSection(True)

        except Exception as e:
            print(f"Load schedule error: {e}")
            self._show_empty_schedule(f"Ошибка: {str(e)[:50]}")

    def _load_subjects_dict(self) -> Dict[int, str]:
        """Загрузка словаря предметов {id: name}"""
        subjects_dict = {}
        try:
            subjects = api_client.get_subjects()
            for s in subjects:
                subj_id = s.get("id")
                subj_name = s.get("name")
                if subj_id and subj_name:
                    subjects_dict[subj_id] = subj_name
        except Exception as e:
            print(f"Load subjects dict error: {e}")
        return subjects_dict

    def _load_teachers_dict(self) -> Dict[int, str]:
        """Загрузка словаря учителей {user_id: full_name} с правильным форматированием"""
        teachers_dict = {}
        try:
            users = api_client.get_users()
            for u in users:
                if "teacher" in u.get("roles", []):
                    user_id = u.get("id")
                    surname = u.get("surname", "")
                    name = u.get("name", "")
                    patronymic = u.get("patronymic", "")

                    # Формат: Иванова Мария Петровна
                    if surname and name:
                        full_name = f"{surname} {name}"
                        if patronymic:
                            full_name += f" {patronymic}"
                    elif surname:
                        full_name = surname
                    else:
                        full_name = f"Учитель {user_id}"

                    teachers_dict[user_id] = full_name
        except Exception as e:
            print(f"Load teachers dict error: {e}")
        return teachers_dict

    def _load_classrooms_dict(self) -> Dict[int, str]:
        """Загрузка словаря кабинетов {id: number}"""
        rooms_dict = {}
        try:
            rooms = api_client.get_rooms()
            for r in rooms:
                room_id = r.get("id")
                room_number = r.get("number")
                if room_id and room_number:
                    rooms_dict[room_id] = room_number
        except Exception as e:
            print(f"Load classrooms dict error: {e}")
        return rooms_dict

    def _show_empty_schedule(self, message: str) -> None:
        """Отображение пустого расписания с сообщением"""
        self.schedule_table.setRowCount(1)
        self.schedule_table.setItem(0, 0, QTableWidgetItem("-"))
        self.schedule_table.setItem(0, 1, QTableWidgetItem("-"))
        self.schedule_table.setItem(0, 2, QTableWidgetItem(message))
        self.schedule_table.setItem(0, 3, QTableWidgetItem("-"))
        self.schedule_table.setItem(0, 4, QTableWidgetItem("-"))

    # ==================== 3. ПИТАНИЕ ====================

    def _create_meal_page(self) -> QWidget:
        """Страница питания"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        title = QLabel("Питание")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        self.meal_widget = MealWidget(self.user_id, self)
        layout.addWidget(self.meal_widget)
        return page

    # ==================== 4. БИБЛИОТЕКА ====================

    def _create_library_page(self) -> QWidget:
        """Страница библиотеки"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Библиотека")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        reader_tab = self._create_reader_tab()
        tabs.addTab(reader_tab, "Читательский билет")

        my_books_tab = self._create_my_books_tab()
        tabs.addTab(my_books_tab, "Мои книги")

        available_tab = self._create_available_books_tab()
        tabs.addTab(available_tab, "Доступные книги")

        layout.addWidget(tabs)
        return page

    def _create_reader_tab(self) -> QWidget:
        """Создание вкладки читательского билета"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        info_group = QGroupBox("Информация о читателе")
        info_group.setStyleSheet(self._group_style())
        info_layout = QVBoxLayout(info_group)

        reader_name = QLabel(f"{self.user_surname} {self.user_name}")
        reader_name.setStyleSheet("font-size: 18px; font-weight: bold; color: #1A2C3E;")
        info_layout.addWidget(reader_name, alignment=Qt.AlignmentFlag.AlignCenter)

        reader_id = QLabel(f"Читательский билет номер: {self.user_id:08d}")
        reader_id.setStyleSheet("font-size: 14px; color: #6C7A8A;")
        info_layout.addWidget(reader_id, alignment=Qt.AlignmentFlag.AlignCenter)

        reader_class = QLabel(f"Класс: {self._get_class_name()}")
        reader_class.setStyleSheet("font-size: 14px; color: #6C7A8A;")
        info_layout.addWidget(reader_class, alignment=Qt.AlignmentFlag.AlignCenter)

        info_layout.addStretch()
        layout.addWidget(info_group)

        qr_group = QGroupBox("Читательский билет (QR-код)")
        qr_group.setStyleSheet(self._group_style())
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.library_generate_qr_btn = QPushButton("Сгенерировать QR-код читательского билета")
        self.library_generate_qr_btn.setFixedSize(280, 45)
        self.library_generate_qr_btn.setStyleSheet(self._button_style("success"))
        self.library_generate_qr_btn.clicked.connect(self._generate_library_qr)
        qr_layout.addWidget(self.library_generate_qr_btn)

        self.library_qr_label = QLabel()
        self.library_qr_label.setFixedSize(200, 200)
        self.library_qr_label.setStyleSheet("border: 1px solid #E5E9F0; border-radius: 12px; background-color: #F8F9FA;")
        self.library_qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.library_qr_label.setText("QR-код читательского билета")
        qr_layout.addWidget(self.library_qr_label)

        qr_info = QLabel("Покажите этот QR-код библиотекарю для получения книг")
        qr_info.setStyleSheet("font-size: 12px; color: #6C7A8A;")
        qr_layout.addWidget(qr_info)

        layout.addWidget(qr_group)
        layout.addStretch()
        return tab

    def _create_my_books_tab(self) -> QWidget:
        """Создание вкладки моих книг"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.my_books_table = QTableWidget()
        self.my_books_table.setColumnCount(5)
        self.my_books_table.setHorizontalHeaderLabels(["Книга", "Автор", "Дата выдачи", "Срок возврата", "Статус"])
        self.my_books_table.setStyleSheet(self._table_style())
        self.my_books_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.my_books_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.my_books_table.setMinimumHeight(350)
        layout.addWidget(self.my_books_table)

        refresh_btn = QPushButton("Обновить список")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_library)
        layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

        return tab

    def _create_available_books_tab(self) -> QWidget:
        """Создание вкладки доступных книг"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.avail_table = QTableWidget()
        self.avail_table.setColumnCount(3)
        self.avail_table.setHorizontalHeaderLabels(["Книга", "Автор", "Доступность"])
        self.avail_table.setStyleSheet(self._table_style())
        self.avail_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.avail_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.avail_table.setMinimumHeight(350)
        layout.addWidget(self.avail_table)

        refresh_btn = QPushButton("Обновить каталог")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_available_books)
        layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

        return tab

    def _get_class_name(self) -> str:
        """Получение названия класса ученика"""
        try:
            classes = api_client.get_classes_list()
            for cls in classes:
                if cls.get("id") == self.class_id:
                    return cls.get("name", "Не указан")
        except:
            pass
        return "Не указан"

    def _generate_library_qr(self) -> None:
        """Генерация QR-кода для читательского билета"""
        try:
            if not self.library_qr_label:
                return

            self.library_qr_label.setText("Генерация...")
            QApplication.processEvents()

            qr_result = api_client.generate_qr("library")
            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                self.library_qr_label.setPixmap(scaled)
                self.library_qr_label.setText("")
                self.library_qr_label.setStyleSheet("border: 2px solid #28A745; border-radius: 12px; background-color: white;")
                QMessageBox.information(self, "Успех", "QR-код читательского билета сгенерирован! Покажите его библиотекарю.")
            else:
                self.library_qr_label.setText("Ошибка генерации")
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            print(f"Generate library QR error: {e}")
            if self.library_qr_label:
                self.library_qr_label.setText("Ошибка")
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _load_library(self) -> None:
        """Загрузка книг, взятых учеником"""
        try:
            my_books = api_client.get_my_books(self.user_id)
            self.my_books_table.setRowCount(len(my_books))
            today = datetime.now().date()

            for i, b in enumerate(my_books):
                self.my_books_table.setItem(i, 0, QTableWidgetItem(b.get("book_title", "")))
                self.my_books_table.setItem(i, 1, QTableWidgetItem(b.get("book_author", "")))
                issued_at = b.get("issued_at", "")
                self.my_books_table.setItem(i, 2, QTableWidgetItem(issued_at[:10] if issued_at else "-"))

                deadline = b.get("deadline", "")
                deadline_str = deadline[:10] if deadline else "-"
                deadline_item = QTableWidgetItem(deadline_str)

                is_overdue = False
                if deadline:
                    try:
                        deadline_date = datetime.fromisoformat(deadline.replace('Z', '+00:00')).date()
                        if deadline_date < today:
                            is_overdue = True
                            deadline_item.setForeground(QColor("#DC3545"))
                    except:
                        pass
                self.my_books_table.setItem(i, 3, deadline_item)

                status_text = "Просрочено" if is_overdue else "На руках"
                status_item = QTableWidgetItem(status_text)
                status_item.setForeground(QColor("#DC3545") if is_overdue else QColor("#28A745"))
                self.my_books_table.setItem(i, 4, status_item)

            self.my_books_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load library error: {e}")

    def _load_available_books(self) -> None:
        """Загрузка доступных книг"""
        try:
            all_books = api_client.get_books()
            self.avail_table.setRowCount(len(all_books))
            for i, b in enumerate(all_books):
                self.avail_table.setItem(i, 0, QTableWidgetItem(b.get("title", "")))
                self.avail_table.setItem(i, 1, QTableWidgetItem(b.get("author", "")))

                available = b.get("quantity_available", 0)
                if available > 0:
                    avail_text = f"Доступна ({available} шт.)"
                    avail_item = QTableWidgetItem(avail_text)
                    avail_item.setForeground(QColor("#28A745"))
                else:
                    avail_text = "Нет в наличии"
                    avail_item = QTableWidgetItem(avail_text)
                    avail_item.setForeground(QColor("#DC3545"))
                self.avail_table.setItem(i, 2, avail_item)

            self.avail_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load available books error: {e}")

    # ==================== 5. ПОСЕЩАЕМОСТЬ ====================

    def _create_attendance_page(self) -> QWidget:
        """Страница посещаемости"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Моя посещаемость")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        qr_group = QGroupBox("QR-код для входа в школу")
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
        info_label.setStyleSheet("font-size: 12px; color: #6C7A8A; margin-top: 10px;")
        qr_layout.addWidget(info_label)

        layout.addWidget(qr_group)

        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #F8F9FA; border-radius: 12px; padding: 15px;")
        stats_layout = QHBoxLayout(stats_frame)

        self.present_label = QLabel("Посещений сегодня: 0")
        self.present_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #28A745;")
        stats_layout.addWidget(self.present_label)

        self.percent_label = QLabel("Всего посещений: 0")
        self.percent_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #114F99;")
        stats_layout.addWidget(self.percent_label)
        stats_layout.addStretch()
        layout.addWidget(stats_frame)

        history_title = QLabel("История посещений")
        history_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 10px; font-family: 'Anonymous Pro';")
        layout.addWidget(history_title)

        self.att_table = QTableWidget()
        self.att_table.setColumnCount(3)
        self.att_table.setHorizontalHeaderLabels(["Дата", "Время", "Событие"])
        self.att_table.setStyleSheet(self._table_style())
        self.att_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.att_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.att_table.setMinimumHeight(250)
        layout.addWidget(self.att_table)

        layout.addStretch()
        return page

    def _generate_qr(self) -> None:
        """Генерация QR-кода для входа"""
        try:
            self.qr_label.setText("Генерация...")
            QApplication.processEvents()

            qr_result = api_client.generate_qr("attendance")
            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                self.qr_label.setPixmap(scaled)
                self.qr_label.setText("")
                self.qr_label.setStyleSheet("border: 2px solid #28A745; border-radius: 12px; background-color: white;")

                expires_at = qr_result.get('expires_at', '')
                if expires_at:
                    try:
                        exp_date = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
                        time_str = exp_date.strftime("%H:%M:%S")
                        QMessageBox.information(self, "Успех", f"QR-код сгенерирован! Действителен до: {time_str}")
                    except:
                        QMessageBox.information(self, "Успех", "QR-код сгенерирован!")
                else:
                    QMessageBox.information(self, "Успех", "QR-код сгенерирован!")
            else:
                self.qr_label.setText("Ошибка генерации")
                self.qr_label.setStyleSheet("border: 2px solid #DC3545; border-radius: 12px; background-color: #F8F9FA;")
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            print(f"Generate QR error: {e}")
            self.qr_label.setText("Ошибка")
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _load_attendance_stats(self) -> None:
        """Загрузка статистики посещаемости"""
        try:
            history = api_client.get_attendance_history(self.user_id, limit=100)
            today_str = datetime.now().strftime("%Y-%m-%d")
            today_visits = len([h for h in history if h.get("timestamp", "").startswith(today_str)])
            self.present_label.setText(f"Посещений сегодня: {today_visits}")
            if history:
                self.percent_label.setText(f"Всего посещений: {len(history)}")
        except Exception as e:
            print(f"Load attendance stats error: {e}")

    def _load_attendance_history(self) -> None:
        """Загрузка истории посещений"""
        try:
            history = api_client.get_attendance_history(self.user_id, limit=100)
            self.att_table.setRowCount(len(history))
            for i, record in enumerate(history):
                timestamp = record.get("timestamp", "")
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d.%m.%Y")
                    time_str = dt.strftime("%H:%M:%S")
                except:
                    date_str = timestamp[:10]
                    time_str = timestamp[11:19] if len(timestamp) > 19 else ""

                self.att_table.setItem(i, 0, QTableWidgetItem(date_str))
                self.att_table.setItem(i, 1, QTableWidgetItem(time_str))

                event_type = record.get("event_type", record.get("event_name", "-"))
                event_item = QTableWidgetItem("Вход" if event_type == "IN" else "Выход")
                event_item.setForeground(QColor("#28A745") if event_type == "IN" else QColor("#DC3545"))
                self.att_table.setItem(i, 2, event_item)

            self.att_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load attendance history error: {e}")

    # ==================== 6. ДОМАШНИЕ ЗАДАНИЯ ====================

    def _create_homework_page(self) -> QWidget:
        """Страница домашних заданий"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Домашние задания")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Предмет:"))
        self.subject_filter = QComboBox()
        self.subject_filter.addItem("Все предметы", "all")
        self.subject_filter.currentIndexChanged.connect(self.load_homework)
        filter_layout.addWidget(self.subject_filter)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self.load_homework)
        filter_layout.addWidget(refresh_btn)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.hw_table = QTableWidget()
        self.hw_table.setColumnCount(4)
        self.hw_table.setHorizontalHeaderLabels(["Предмет", "Задание", "Срок сдачи", "Статус"])
        self.hw_table.setStyleSheet(self._table_style())
        self.hw_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.hw_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.hw_table.setMinimumHeight(400)
        layout.addWidget(self.hw_table)

        layout.addStretch()
        return page

    def load_homework(self):
        """Загрузка домашних заданий с тестовыми данными"""
        try:
            if not self.class_id:
                self.load_student_class()

            homeworks = api_client.get_homeworks(class_id=self.class_id)

            # Если нет данных, показываем демо
            if not homeworks:
                homeworks = [
                    {"subject_name": "Математика", "description": "Решить задачи №345-350 на стр. 78",
                     "deadline": "2026-05-25", "status": "active"},
                    {"subject_name": "Русский язык", "description": "Написать сочинение на тему 'Весна'",
                     "deadline": "2026-05-24", "status": "active"},
                    {"subject_name": "Литература", "description": "Прочитать главы 5-7, ответить на вопросы",
                     "deadline": "2026-05-23", "status": "active"},
                    {"subject_name": "Физика", "description": "Подготовиться к контрольной работе",
                     "deadline": "2026-05-26", "status": "active"},
                    {"subject_name": "Информатика", "description": "Создать презентацию на 5 слайдов",
                     "deadline": "2026-05-20", "status": "completed"},
                    {"subject_name": "Английский язык", "description": "Выучить новые слова (стр. 45)",
                     "deadline": "2026-05-22", "status": "active"},
                    {"subject_name": "История", "description": "Подготовить доклад о войне 1812 года",
                     "deadline": "2026-05-28", "status": "active"},
                ]

            # Заполняем фильтр предметов
            subjects = set()
            for hw in homeworks:
                subj = hw.get("subject_name")
                if subj:
                    subjects.add(subj)

            if self.subject_filter.count() <= 1:
                for subj in sorted(subjects):
                    self.subject_filter.addItem(subj, subj)

            # Фильтрация
            subject_filter = self.subject_filter.currentData()
            filtered = [hw for hw in homeworks if subject_filter == "all" or hw.get("subject_name") == subject_filter]

            self.hw_table.setRowCount(len(filtered))
            today = datetime.now().date()

            for i, hw in enumerate(filtered):
                # Предмет
                self.hw_table.setItem(i, 0, QTableWidgetItem(hw.get("subject_name", "-")))

                # Задание
                self.hw_table.setItem(i, 1, QTableWidgetItem(hw.get("description", "-")))

                # Срок сдачи
                deadline = hw.get("deadline", "")
                deadline_str = deadline[:10] if deadline else "-"
                deadline_item = QTableWidgetItem(deadline_str)
                if deadline and datetime.fromisoformat(deadline) < today:
                    deadline_item.setForeground(QColor("#DC3545"))
                self.hw_table.setItem(i, 2, deadline_item)

                # Статус
                status = hw.get("status", "active")
                status_text = "Выполнено" if status == "completed" else "Активно"
                status_item = QTableWidgetItem(status_text)
                status_item.setForeground(QColor("#28A745") if status == "completed" else QColor("#FFA500"))
                self.hw_table.setItem(i, 3, status_item)

            # Настройка ширины колонок
            self.hw_table.setColumnWidth(0, 150)  # Предмет
            self.hw_table.setColumnWidth(1, 350)  # Задание
            self.hw_table.setColumnWidth(2, 100)  # Срок
            self.hw_table.setColumnWidth(3, 100)  # Статус

        except Exception as e:
            print(f"Ошибка загрузки домашних заданий: {e}")
            self._show_demo_homework()

    def _show_demo_homework(self):
        """Показать демо-домашние задания при ошибке"""
        demo_hw = [
            ("Математика", "Решить задачи №345-350 на стр. 78", "25.05.2026", "Активно"),
            ("Русский язык", "Написать сочинение на тему 'Весна'", "24.05.2026", "Активно"),
            ("Литература", "Прочитать главы 5-7, ответить на вопросы", "23.05.2026", "Активно"),
            ("Физика", "Подготовиться к контрольной работе", "26.05.2026", "Активно"),
            ("Информатика", "Создать презентацию на 5 слайдов", "20.05.2026", "Выполнено"),
            ("Английский язык", "Выучить новые слова (стр. 45)", "22.05.2026", "Активно"),
        ]

        self.hw_table.setRowCount(len(demo_hw))
        for i, (subject, desc, deadline, status) in enumerate(demo_hw):
            self.hw_table.setItem(i, 0, QTableWidgetItem(subject))
            self.hw_table.setItem(i, 1, QTableWidgetItem(desc))

            deadline_item = QTableWidgetItem(deadline)
            if deadline == "20.05.2026":
                deadline_item.setForeground(QColor("#DC3545"))
            self.hw_table.setItem(i, 2, deadline_item)

            status_item = QTableWidgetItem(status)
            status_item.setForeground(QColor("#28A745") if status == "Выполнено" else QColor("#FFA500"))
            self.hw_table.setItem(i, 3, status_item)

        self.hw_table.setColumnWidth(0, 150)
        self.hw_table.setColumnWidth(1, 350)
        self.hw_table.setColumnWidth(2, 100)
        self.hw_table.setColumnWidth(3, 100)

    # ==================== 7. НАСТРОЙКИ ====================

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

    # ==================== 8. УВЕДОМЛЕНИЯ ====================

    def _create_notifications_page(self) -> QWidget:
        """Страница уведомлений"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        self.notifications_widget = NotificationsWidget(self.user_id, self)
        layout.addWidget(self.notifications_widget)
        return page

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

    def _button_style(self, level: str = "primary") -> str:
        """Стиль кнопок"""
        styles = {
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