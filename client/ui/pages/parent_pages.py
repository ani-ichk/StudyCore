"""Главное окно для родителя - работа только через API"""

from datetime import datetime
from typing import Dict, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QComboBox, QPushButton, QFrame, QMessageBox, QGroupBox,
    QFormLayout, QSpinBox, QDialog, QDialogButtonBox, QProgressBar, QTabWidget
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow
from client.ui.modules import MealWidget, NotificationsWidget, SettingsWidget


class ParentTopUpDialog(QDialog):
    """Диалог пополнения баланса питания ребенка"""

    def __init__(self, child_name: str, current_balance: float, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Пополнение баланса - {child_name}")
        self.setFixedSize(400, 300)
        self.child_name = child_name
        self.current_balance = current_balance
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"Ребенок: {self.child_name}"))
        layout.addWidget(QLabel(f"Текущий баланс: {self.current_balance:.2f} руб."))

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)

        self.amount_spin = QSpinBox()
        self.amount_spin.setRange(10, 10000)
        self.amount_spin.setValue(100)
        self.amount_spin.setSuffix(" руб.")

        self.payment_method = QComboBox()
        self.payment_method.addItems(["Банковская карта", "СБП", "Наличные"])

        form_layout.addRow("Сумма:", self.amount_spin)
        form_layout.addRow("Способ оплаты:", self.payment_method)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self) -> Dict:
        """Получение данных из формы"""
        return {
            'amount': self.amount_spin.value(),
            'payment_method': self.payment_method.currentText()
        }


class ParentMainWindow(BaseMainWindow):
    """Главное окно родителя"""

    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="parent",
                 available_roles=None, email="", phone="", patronymic=""):
        if available_roles is None:
            available_roles = ["parent"]
        super().__init__(user_id, user_name, user_surname, current_role,
                        available_roles, email, phone, patronymic)
        self.role_changed.connect(self._switch_role)
        self.children = self._load_children()
        self.notifications_widget = None
        self._create_pages()

    def _switch_role(self, new_role: str) -> None:
        """Переключение роли"""
        print(f"ParentMainWindow: смена роли на {new_role}")
        self.role_changed.emit(new_role)

    def _load_children(self) -> List[Dict]:
        """Загрузка детей родителя через API"""
        try:
            children_data = api_client.get_parent_children(self.user_id)
            if children_data:
                return [
                    {
                        'user_id': child.get('user_id'),
                        'surname': child.get('surname', ''),
                        'name': child.get('name', ''),
                        'class_name': child.get('class_name', '')
                    }
                    for child in children_data
                ]
        except Exception as e:
            print(f"Load children error: {e}")
        return []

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
            ("Дневник", 0),
            ("Расписание", 1),
            ("Питание", 2),
            ("Библиотека", 3),
            ("Посещаемость", 4),
            ("Успеваемость", 5),
            ("Домашние задания", 6),
            ("Настройки", 7),
            ("Уведомления", 8),
            ("Мой профиль", 9)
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
            0: self._create_diary_page(),           # Дневник
            1: self._create_schedule_page(),        # Расписание
            2: self._create_meal_page(),            # Питание
            3: self._create_library_page(),         # Библиотека
            4: self._create_attendance_page(),      # Посещаемость
            5: self._create_progress_page(),        # Успеваемость
            6: self._create_homework_page(),        # Домашние задания
            7: self._create_settings_page(),        # Настройки
            8: self._create_notifications_page(),   # Уведомления
            9: self.create_profile_page(),          # Мой профиль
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
                self._load_progress()
                self._load_homework()
            elif index == 1:
                self._load_schedule()
            elif index == 2:
                self._load_meal_balance()
                self._load_menu()
            elif index == 3:
                self._load_library_books()
            elif index == 4:
                self._load_attendance_history()
            elif index == 5:
                self._load_progress()
            elif index == 6:
                self._load_homework()
            elif index == 8 and self.notifications_widget:
                self.notifications_widget.load_notifications()

    # ==================== 1. ДНЕВНИК ====================

    def _create_diary_page(self) -> QWidget:
        """Страница дневника с вкладками"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Дневник")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.diary_child_combo = QComboBox()
        for child in self.children:
            display = f"{child.get('surname', '')} {child.get('name', '')}"
            class_name = child.get('class_name', '')
            if class_name:
                display += f" ({class_name})"
            self.diary_child_combo.addItem(display, child.get('user_id'))
        self.diary_child_combo.currentIndexChanged.connect(self._on_diary_child_changed)
        child_layout.addWidget(self.diary_child_combo)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        diary_tabs = QTabWidget()
        diary_tabs.setStyleSheet(self._tab_style())

        grades_tab = self._create_grades_tab()
        diary_tabs.addTab(grades_tab, "Оценки")

        progress_tab = self._create_progress_tab()
        diary_tabs.addTab(progress_tab, "Успеваемость")

        homework_tab = self._create_homework_tab()
        diary_tabs.addTab(homework_tab, "Домашние задания")

        layout.addWidget(diary_tabs)
        layout.addStretch()
        return page

    def _create_grades_tab(self) -> QWidget:
        """Создание вкладки с оценками"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.grade_table = QTableWidget()
        self.grade_table.setColumnCount(4)
        self.grade_table.setHorizontalHeaderLabels(["Предмет", "Оценка", "Дата", "Учитель"])
        self.grade_table.setStyleSheet(self._table_style())
        self.grade_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.grade_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.grade_table.setMinimumHeight(300)
        layout.addWidget(self.grade_table)

        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #F8F9FA; border-radius: 12px; padding: 10px;")
        stats_layout = QHBoxLayout(stats_frame)

        self.avg_grade_label = QLabel("Средний балл: 0.00")
        self.avg_grade_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #114F99;")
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
        return tab

    def _create_progress_tab(self) -> QWidget:
        """Создание вкладки с успеваемостью по предметам"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.subject_table = QTableWidget()
        self.subject_table.setColumnCount(4)
        self.subject_table.setHorizontalHeaderLabels(["Предмет", "Средний балл", "Оценок", "Успеваемость"])
        self.subject_table.setStyleSheet(self._table_style())
        self.subject_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.subject_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.subject_table.setMinimumHeight(300)
        layout.addWidget(self.subject_table)

        return tab

    def _create_homework_tab(self) -> QWidget:
        """Создание вкладки с домашними заданиями"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Предмет:"))
        self.hw_subject_filter = QComboBox()
        self.hw_subject_filter.addItem("Все предметы", "all")
        self.hw_subject_filter.currentIndexChanged.connect(self._load_homework)
        filter_layout.addWidget(self.hw_subject_filter)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.hw_table = QTableWidget()
        self.hw_table.setColumnCount(4)
        self.hw_table.setHorizontalHeaderLabels(["Предмет", "Задание", "Срок сдачи", "Статус"])
        self.hw_table.setStyleSheet(self._table_style())
        self.hw_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.hw_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.hw_table.setMinimumHeight(300)
        layout.addWidget(self.hw_table)

        return tab

    def _on_diary_child_changed(self) -> None:
        """Обработчик смены ребенка в дневнике"""
        self._load_grades()
        self._load_progress()
        self._load_homework()

    def _load_grades(self) -> None:
        """Загрузка оценок выбранного ребенка"""
        child_id = self.diary_child_combo.currentData()
        if not child_id:
            return

        try:
            grades = api_client.get_grades(child_id)
            self.grade_table.setRowCount(len(grades))
            total = 0
            for i, g in enumerate(grades):
                self.grade_table.setItem(i, 0, QTableWidgetItem(g.get("subject_name", "")))
                grade_value = g.get("value", 0)
                grade_item = QTableWidgetItem(str(grade_value))
                grade_item.setForeground(self._get_grade_color(grade_value))
                grade_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.grade_table.setItem(i, 1, grade_item)
                self.grade_table.setItem(i, 2, QTableWidgetItem(g.get("date", "")[:10]))
                self.grade_table.setItem(i, 3, QTableWidgetItem(g.get("teacher_name", "")))
                total += grade_value

            if grades:
                avg = total / len(grades)
                self.avg_grade_label.setText(f"Средний балл: {avg:.2f}")
                self.progress_bar.setValue(int(avg / 5 * 100))
            else:
                self.avg_grade_label.setText("Средний балл: нет оценок")
                self.progress_bar.setValue(0)
        except Exception as e:
            print(f"Load grades error: {e}")

    def _get_grade_color(self, grade: int) -> QColor:
        """Получение цвета для оценки"""
        if grade >= 4:
            return QColor("#28A745")
        elif grade == 3:
            return QColor("#FFA500")
        return QColor("#DC3545")

    def _load_progress(self) -> None:
        """Загрузка успеваемости по предметам"""
        child_id = self.diary_child_combo.currentData()
        if not child_id:
            return

        try:
            grades = api_client.get_grades(child_id)
            subjects_data = {}
            for g in grades:
                subject = g.get("subject_name", "Неизвестно")
                value = g.get("value", 0)
                if subject not in subjects_data:
                    subjects_data[subject] = {"total": 0, "count": 0}
                subjects_data[subject]["total"] += value
                subjects_data[subject]["count"] += 1

            self.subject_table.setRowCount(len(subjects_data))
            for i, (subject, data) in enumerate(subjects_data.items()):
                avg = data["total"] / data["count"] if data["count"] > 0 else 0
                self.subject_table.setItem(i, 0, QTableWidgetItem(subject))

                avg_item = QTableWidgetItem(f"{avg:.2f}")
                if avg >= 4.5:
                    avg_item.setForeground(QColor("#28A745"))
                elif avg >= 3.5:
                    avg_item.setForeground(QColor("#114F99"))
                else:
                    avg_item.setForeground(QColor("#FFA500"))
                self.subject_table.setItem(i, 1, avg_item)

                self.subject_table.setItem(i, 2, QTableWidgetItem(str(data["count"])))
                success_rate = (avg / 5) * 100
                self.subject_table.setItem(i, 3, QTableWidgetItem(f"{success_rate:.1f}%"))
        except Exception as e:
            print(f"Load progress error: {e}")

    def _load_homework(self) -> None:
        """Загрузка домашних заданий"""
        child_id = self.diary_child_combo.currentData()
        if not child_id:
            return

        try:
            student_info = api_client.get_student_info(child_id)
            class_id = student_info.get('class_id') if student_info else None

            homeworks = api_client.get_homeworks(class_id=class_id) if class_id else []
            subject_filter = self.hw_subject_filter.currentData()

            if self.hw_subject_filter.count() <= 1:
                subjects = {hw.get("subject_name") for hw in homeworks if hw.get("subject_name")}
                for subj in sorted(subjects):
                    self.hw_subject_filter.addItem(subj, subj)

            filtered = [hw for hw in homeworks if subject_filter == "all" or hw.get("subject_name") == subject_filter]

            self.hw_table.setRowCount(len(filtered))
            for i, hw in enumerate(filtered):
                self.hw_table.setItem(i, 0, QTableWidgetItem(hw.get("subject_name", "-")))
                self.hw_table.setItem(i, 1, QTableWidgetItem(hw.get("description", "-")))

                deadline = hw.get("deadline", "")
                deadline_str = deadline[:10] if deadline else "-"
                deadline_item = QTableWidgetItem(deadline_str)
                if deadline and datetime.now() > datetime.fromisoformat(deadline.replace('Z', '+00:00')):
                    deadline_item.setForeground(QColor("#DC3545"))
                self.hw_table.setItem(i, 2, deadline_item)

                status = hw.get("status", "active")
                status_text = "Выполнено" if status == "completed" else "Активно"
                status_item = QTableWidgetItem(status_text)
                status_item.setForeground(QColor("#28A745") if status == "completed" else QColor("#FFA500"))
                self.hw_table.setItem(i, 3, status_item)
        except Exception as e:
            print(f"Load homework error: {e}")

    # ==================== 2. РАСПИСАНИЕ ====================

    def _create_schedule_page(self) -> QWidget:
        """Страница расписания"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Расписание уроков")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.schedule_child = QComboBox()
        for child in self.children:
            display = f"{child.get('surname', '')} {child.get('name', '')}"
            self.schedule_child.addItem(display, child.get('user_id'))
        self.schedule_child.currentIndexChanged.connect(self._load_schedule)
        child_layout.addWidget(self.schedule_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        filter_layout = QHBoxLayout()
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
        self.schedule_table.setColumnCount(5)
        self.schedule_table.setHorizontalHeaderLabels(["№ урока", "Время", "Предмет", "Учитель", "Кабинет"])
        self.schedule_table.setStyleSheet(self._table_style())
        self.schedule_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.schedule_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.schedule_table.setMinimumHeight(400)
        layout.addWidget(self.schedule_table)

        return page

    def _load_schedule(self) -> None:
        """Загрузка расписания выбранного ребенка"""
        child_id = self.schedule_child.currentData()
        if not child_id:
            return

        day_index = self.day_combo.currentIndex()
        day_of_week = day_index + 1

        try:
            student_info = api_client.get_student_info(child_id)
            class_id = student_info.get('class_id') if student_info else None

            if class_id:
                teachers_dict = self._load_teachers_dict()
                schedule = api_client.get_schedule(class_id=class_id, day_of_week=day_of_week)

                if not schedule:
                    self.schedule_table.setRowCount(1)
                    self.schedule_table.setItem(0, 0, QTableWidgetItem(""))
                    self.schedule_table.setItem(0, 1, QTableWidgetItem(""))
                    self.schedule_table.setItem(0, 2, QTableWidgetItem("Нет уроков на этот день"))
                else:
                    self.schedule_table.setRowCount(len(schedule))
                    for i, lesson in enumerate(schedule):
                        self.schedule_table.setItem(i, 0, QTableWidgetItem(str(lesson.get("lesson_number", i + 1))))

                        start = lesson.get("start_time", "")[:5] if lesson.get("start_time") else ""
                        end = lesson.get("end_time", "")[:5] if lesson.get("end_time") else ""
                        self.schedule_table.setItem(i, 1, QTableWidgetItem(f"{start} - {end}" if start else "-"))

                        self.schedule_table.setItem(i, 2, QTableWidgetItem(lesson.get("subject_name", "-")))

                        teacher_id = lesson.get("teacher_id")
                        teacher_name = teachers_dict.get(teacher_id, lesson.get("teacher_name", "-"))
                        self.schedule_table.setItem(i, 3, QTableWidgetItem(teacher_name))

                        self.schedule_table.setItem(i, 4, QTableWidgetItem(lesson.get("classroom_number", "-")))

                    self.schedule_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load schedule error: {e}")

    def _load_teachers_dict(self) -> Dict[int, str]:
        """Загрузка словаря учителей с инициалами"""
        teachers_dict = {}
        try:
            users = api_client.get_users()
            for u in users:
                if "teacher" in u.get("roles", []):
                    user_id = u.get("id")
                    surname = u.get("surname", "")
                    name = u.get("name", "")
                    patronymic = u.get("patronymic", "")

                    name_initial = name[0] + "." if name else ""
                    patronymic_initial = patronymic[0] + "." if patronymic else ""

                    if name_initial and patronymic_initial:
                        full_name = f"{surname} {name_initial}{patronymic_initial}"
                    elif name_initial:
                        full_name = f"{surname} {name_initial}"
                    else:
                        full_name = surname

                    teachers_dict[user_id] = full_name
        except Exception as e:
            print(f"Load teachers dict error: {e}")
        return teachers_dict

    # ==================== 3. ПИТАНИЕ ====================

    def _create_meal_page(self) -> QWidget:
        """Страница питания"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Питание")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.meal_child = QComboBox()
        for child in self.children:
            display = f"{child.get('surname', '')} {child.get('name', '')}"
            self.meal_child.addItem(display, child.get('user_id'))
        self.meal_child.currentIndexChanged.connect(self._load_meal_balance)
        child_layout.addWidget(self.meal_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        balance_group = QGroupBox("Баланс питания")
        balance_group.setStyleSheet(self._group_style())
        balance_layout = QVBoxLayout(balance_group)
        balance_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.balance_label = QLabel("Загрузка...")
        self.balance_label.setStyleSheet("font-size: 32px; font-weight: bold; color: #28A745; padding: 20px;")
        self.balance_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        balance_layout.addWidget(self.balance_label)

        self.topup_btn = QPushButton("Пополнить баланс")
        self.topup_btn.setFixedSize(200, 45)
        self.topup_btn.setStyleSheet(self._button_style("success"))
        self.topup_btn.clicked.connect(self._topup_balance)
        balance_layout.addWidget(self.topup_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(balance_group)

        menu_group = QGroupBox("Меню на сегодня")
        menu_group.setStyleSheet(self._group_style())
        menu_layout = QVBoxLayout(menu_group)

        self.menu_label = QLabel("Загрузка меню...")
        self.menu_label.setStyleSheet("font-size: 14px; padding: 15px;")
        self.menu_label.setWordWrap(True)
        menu_layout.addWidget(self.menu_label)

        layout.addWidget(menu_group)

        history_title = QLabel("История операций")
        history_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 10px; font-family: 'Anonymous Pro';")
        layout.addWidget(history_title)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Дата", "Тип", "Сумма", "Назначение"])
        self.history_table.setStyleSheet(self._table_style())
        self.history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.history_table.setMinimumHeight(250)
        layout.addWidget(self.history_table)

        self._load_meal_balance()
        self._load_menu()
        return page

    def _load_meal_balance(self) -> None:
        """Загрузка баланса питания выбранного ребенка"""
        if not hasattr(self, 'meal_child') or self.meal_child.currentData() is None:
            return

        child_id = self.meal_child.currentData()
        if not child_id:
            return

        try:
            balance = api_client.get_meal_balance(child_id)
            self.balance_label.setText(f"{balance:.2f} руб.")

            transactions = api_client.get_meal_transactions(child_id, limit=50)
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
                is_deposit = trans_type in ["DEPOSIT", "deposit"]
                type_text = "Пополнение" if is_deposit else "Списание"
                type_color = QColor("#28A745") if is_deposit else QColor("#DC3545")
                amount_text = f"+{trans.get('amount', 0):.2f} руб." if is_deposit else f"-{trans.get('amount', 0):.2f} руб."

                type_item = QTableWidgetItem(type_text)
                type_item.setForeground(type_color)
                self.history_table.setItem(i, 1, type_item)

                amount_item = QTableWidgetItem(amount_text)
                amount_item.setForeground(type_color)
                self.history_table.setItem(i, 2, amount_item)
                self.history_table.setItem(i, 3, QTableWidgetItem(trans.get("description", "-")))
        except Exception as e:
            print(f"Load meal balance error: {e}")
            self.balance_label.setText("0.00 руб.")

    def _load_menu(self) -> None:
        """Загрузка меню на сегодня"""
        try:
            menu = api_client.get_today_menu()
            if menu:
                menu_text = f"Завтрак: {menu.get('breakfast', 'Не указано')}\n\n"
                menu_text += f"Обед: {menu.get('lunch', 'Не указано')}\n\n"
                menu_text += f"Полдник: {menu.get('snack', 'Не указано')}"
                self.menu_label.setText(menu_text)
            else:
                self.menu_label.setText("Меню на сегодня не загружено")
        except Exception as e:
            print(f"Load menu error: {e}")
            self.menu_label.setText("Ошибка загрузки меню")

    def _topup_balance(self) -> None:
        """Пополнение баланса питания ребенка"""
        if not hasattr(self, 'meal_child') or self.meal_child.currentData() is None:
            QMessageBox.warning(self, "Ошибка", "Выберите ребенка")
            return

        child_id = self.meal_child.currentData()
        child = next((c for c in self.children if c.get('user_id') == child_id), None)

        if not child:
            QMessageBox.warning(self, "Ошибка", "Ребенок не найден")
            return

        try:
            current_balance = api_client.get_meal_balance(child_id)
            child_name = f"{child.get('surname', '')} {child.get('name', '')}"

            dialog = ParentTopUpDialog(child_name, current_balance, self)
            if dialog.exec():
                data = dialog.get_data()
                amount = data['amount']
                payment_method = data['payment_method']
                description = f"Пополнение баланса через {payment_method} (родитель)"

                if api_client.topup_meal(child_id, amount, description):
                    QMessageBox.information(self, "Успех", f"Баланс пополнен на {amount} руб.!")
                    self._load_meal_balance()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось пополнить баланс")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при пополнении: {str(e)}")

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

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.lib_child = QComboBox()
        for child in self.children:
            display = f"{child.get('surname', '')} {child.get('name', '')}"
            self.lib_child.addItem(display, child.get('user_id'))
        self.lib_child.currentIndexChanged.connect(self._load_library_books)
        child_layout.addWidget(self.lib_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        self.books_table = QTableWidget()
        self.books_table.setColumnCount(4)
        self.books_table.setHorizontalHeaderLabels(["Книга", "Автор", "Дата выдачи", "Срок возврата"])
        self.books_table.setStyleSheet(self._table_style())
        self.books_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.books_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.books_table.setMinimumHeight(400)
        layout.addWidget(self.books_table)

        return page

    def _load_library_books(self) -> None:
        """Загрузка книг, взятых ребенком"""
        child_id = self.lib_child.currentData()
        if not child_id:
            return

        try:
            books = api_client.get_my_books(child_id)
            self.books_table.setRowCount(len(books))
            for i, b in enumerate(books):
                self.books_table.setItem(i, 0, QTableWidgetItem(b.get("book_title", "")))
                self.books_table.setItem(i, 1, QTableWidgetItem(b.get("book_author", "")))
                issued_at = b.get("issued_at", "")
                self.books_table.setItem(i, 2, QTableWidgetItem(issued_at[:10] if issued_at else "-"))

                deadline = b.get("deadline", "")
                deadline_item = QTableWidgetItem(deadline[:10] if deadline else "-")
                if deadline and datetime.now() > datetime.fromisoformat(deadline.replace('Z', '+00:00')):
                    deadline_item.setForeground(QColor("#DC3545"))
                self.books_table.setItem(i, 3, deadline_item)
        except Exception as e:
            print(f"Load library books error: {e}")

    # ==================== 5. ПОСЕЩАЕМОСТЬ ====================

    def _create_attendance_page(self) -> QWidget:
        """Страница посещаемости"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Посещаемость")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.att_child = QComboBox()
        for child in self.children:
            display = f"{child.get('surname', '')} {child.get('name', '')}"
            self.att_child.addItem(display, child.get('user_id'))
        self.att_child.currentIndexChanged.connect(self._load_attendance_history)
        child_layout.addWidget(self.att_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #F8F9FA; border-radius: 12px; padding: 15px;")
        stats_layout = QHBoxLayout(stats_frame)

        self.attendance_percent_label = QLabel("Посещаемость: 0%")
        self.attendance_percent_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #114F99;")
        stats_layout.addWidget(self.attendance_percent_label)

        self.total_visits_label = QLabel("Всего посещений: 0")
        self.total_visits_label.setStyleSheet("font-size: 14px; color: #6C7A8A;")
        stats_layout.addWidget(self.total_visits_label)
        stats_layout.addStretch()
        layout.addWidget(stats_frame)

        self.att_table = QTableWidget()
        self.att_table.setColumnCount(3)
        self.att_table.setHorizontalHeaderLabels(["Дата", "Время", "Событие"])
        self.att_table.setStyleSheet(self._table_style())
        self.att_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.att_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.att_table.setMinimumHeight(350)
        layout.addWidget(self.att_table)

        return page

    def _load_attendance_history(self) -> None:
        """Загрузка истории посещений ребенка"""
        child_id = self.att_child.currentData()
        if not child_id:
            return

        try:
            history = api_client.get_attendance_history(child_id, limit=100)
            self.att_table.setRowCount(len(history))

            total_visits = 0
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
                if event_type == "IN":
                    event_item.setForeground(QColor("#28A745"))
                    total_visits += 1
                else:
                    event_item.setForeground(QColor("#DC3545"))
                self.att_table.setItem(i, 2, event_item)

            self.total_visits_label.setText(f"Всего посещений: {total_visits}")
            percent = min(100, int(total_visits / 20 * 100)) if total_visits > 0 else 0
            self.attendance_percent_label.setText(f"Посещаемость: {percent}%")
        except Exception as e:
            print(f"Load attendance history error: {e}")

    # ==================== 6. УСПЕВАЕМОСТЬ ====================

    def _create_progress_page(self) -> QWidget:
        """Страница успеваемости по предметам"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Успеваемость")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.progress_child = QComboBox()
        for child in self.children:
            display = f"{child.get('surname', '')} {child.get('name', '')}"
            self.progress_child.addItem(display, child.get('user_id'))
        self.progress_child.currentIndexChanged.connect(self._load_progress)
        child_layout.addWidget(self.progress_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        self.subject_table = QTableWidget()
        self.subject_table.setColumnCount(4)
        self.subject_table.setHorizontalHeaderLabels(["Предмет", "Средний балл", "Оценок", "Успеваемость"])
        self.subject_table.setStyleSheet(self._table_style())
        self.subject_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.subject_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.subject_table.setMinimumHeight(400)
        layout.addWidget(self.subject_table)

        return page

    # ==================== 7. ДОМАШНИЕ ЗАДАНИЯ ====================

    def _create_homework_page(self) -> QWidget:
        """Страница домашних заданий"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Домашние задания")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.homework_child = QComboBox()
        for child in self.children:
            display = f"{child.get('surname', '')} {child.get('name', '')}"
            self.homework_child.addItem(display, child.get('user_id'))
        self.homework_child.currentIndexChanged.connect(self._load_homework)
        child_layout.addWidget(self.homework_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Предмет:"))
        self.hw_subject_filter = QComboBox()
        self.hw_subject_filter.addItem("Все предметы", "all")
        self.hw_subject_filter.currentIndexChanged.connect(self._load_homework)
        filter_layout.addWidget(self.hw_subject_filter)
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

        return page

    # ==================== 8. НАСТРОЙКИ ====================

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

    def _save_settings(self) -> None:
        """Сохранение настроек"""
        QMessageBox.information(self, "Успех", "Настройки сохранены!")

    # ==================== 9. УВЕДОМЛЕНИЯ ====================

    def _create_notifications_page(self) -> QWidget:
        """Страница уведомлений"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        self.notifications_widget = NotificationsWidget(self.user_id, self)
        layout.addWidget(self.notifications_widget)
        return page

    def _load_notifications(self) -> None:
        """Загрузка уведомлений"""
        if self.notifications_widget:
            self.notifications_widget.load_notifications()

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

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
        return styles.get(level, styles["success"])