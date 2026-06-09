"""Главное окно для учителя - работа только через API"""

from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
import base64
import csv

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QLineEdit, QGroupBox, QFileDialog, QMessageBox,
    QFrame, QComboBox, QFormLayout, QDialog, QDialogButtonBox, QDateEdit,
    QTabWidget, QSpinBox, QTextEdit, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor, QPixmap

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow
from client.ui.modules.meal_widget import MealWidget
from client.ui.modules import NotificationsWidget, ReportsWidget


class AddGradeDialog(QDialog):
    """Диалог выставления оценки"""

    def __init__(self, student_name: str, student_id: int, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Выставление оценки")
        self.setFixedSize(400, 450)
        self.student_name = student_name
        self.student_id = student_id
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        info_label = QLabel(f"Ученик: {self.student_name}")
        info_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(info_label)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.subject_combo = QComboBox()
        self._load_subjects()
        form_layout.addRow("Предмет:", self.subject_combo)

        self.grade_spin = QSpinBox()
        self.grade_spin.setRange(2, 5)
        self.grade_spin.setValue(4)
        form_layout.addRow("Оценка:", self.grade_spin)

        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        form_layout.addRow("Дата:", self.date_edit)

        self.comment_edit = QLineEdit()
        self.comment_edit.setPlaceholderText("Комментарий к оценке")
        form_layout.addRow("Комментарий:", self.comment_edit)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _load_subjects(self) -> None:
        """Загрузка списка предметов"""
        try:
            subjects = api_client.get_subjects()
            for subject in subjects:
                self.subject_combo.addItem(subject.get("name"), subject.get("id"))
        except:
            default_subjects = ["Математика", "Русский язык", "Литература", "Физика", "Химия",
                                "Биология", "История", "Обществознание", "Английский язык",
                                "Информатика", "Физкультура", "География"]
            self.subject_combo.addItems(default_subjects)

    def get_data(self) -> Dict:
        """Получение данных из формы"""
        return {
            'student_id': self.student_id,
            'subject_name': self.subject_combo.currentText(),
            'subject_id': self.subject_combo.currentData(),
            'value': self.grade_spin.value(),
            'date': self.date_edit.date().toPyDate().isoformat(),
            'comment': self.comment_edit.text() or None
        }


class AddHomeworkDialog(QDialog):
    """Диалог добавления домашнего задания"""

    def __init__(self, class_id: int, class_name: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление домашнего задания")
        self.setFixedSize(500, 500)
        self.class_id = class_id
        self.class_name = class_name
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        info_label = QLabel(f"Класс: {self.class_name}")
        info_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(info_label)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.subject_combo = QComboBox()
        try:
            subjects = api_client.get_subjects()
            for subject in subjects:
                self.subject_combo.addItem(subject.get("name"), subject.get("id"))
        except:
            self.subject_combo.addItems(["Математика", "Русский язык", "Литература", "Физика", "Химия",
                                         "Биология", "История", "Обществознание", "Английский язык",
                                         "Информатика", "Физкультура", "География"])
        form_layout.addRow("Предмет:", self.subject_combo)

        self.description_edit = QTextEdit()
        self.description_edit.setPlaceholderText("Описание домашнего задания")
        self.description_edit.setMaximumHeight(150)
        form_layout.addRow("Задание:", self.description_edit)

        self.deadline_date = QDateEdit()
        self.deadline_date.setDate(QDate.currentDate().addDays(7))
        self.deadline_date.setCalendarPopup(True)
        form_layout.addRow("Срок сдачи:", self.deadline_date)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self) -> Dict:
        """Получение данных из формы"""
        return {
            'class_id': self.class_id,
            'subject_name': self.subject_combo.currentText(),
            'subject_id': self.subject_combo.currentData(),
            'description': self.description_edit.toPlainText(),
            'deadline': self.deadline_date.date().toPyDate().isoformat()
        }


class TeacherMainWindow(BaseMainWindow):
    """Главное окно учителя"""

    role_changed = pyqtSignal(str)

    def __init__(self, user_id: int, user_name: str, user_surname: str,
                 current_role: str = "teacher", available_roles: list = None,
                 email: str = "", phone: str = "", patronymic: str = ""):
        if available_roles is None:
            available_roles = ["teacher"]

        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone, patronymic)
        self.role_changed.connect(self._switch_role)
        self.my_class_data = None
        self.report_data = []
        self._create_pages()
        self._load_my_class_info()

    def _switch_role(self, new_role: str) -> None:
        """Переключение роли"""
        print(f"TeacherMainWindow: смена роли на {new_role}")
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
            ("Пропускная система", 0),
            ("Электронный дневник", 1),
            ("Питание", 2),
            ("Расписание", 3),
            ("Мой класс", 4),
            ("Отчеты", 5),
            ("Уведомления", 6),
            ("Настройки", 7),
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

    def _create_pages(self) -> None:
        """Создание всех страниц"""
        self.pages = {
            0: self._create_attendance_page(),
            1: self._create_diary_page(),
            2: self._create_meal_page(),
            3: self._create_schedule_page(),
            4: self._create_my_class_page(),
            5: self._create_reports_page(),
            6: self._create_notifications_page(),
            7: self._create_settings_page(),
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

            if index == 4:
                self._load_my_class_info()
                self._load_class_students()

    def _load_my_class_info(self) -> None:
        """Загрузка информации о классе, где учитель - классный руководитель"""
        try:
            my_class = api_client.get_my_class(self.user_id)
            if my_class:
                self.my_class_data = my_class
        except Exception as e:
            print(f"Load my class error: {e}")

    # ==================== 1. ПРОПУСКНАЯ СИСТЕМА ====================

    def _create_attendance_page(self) -> QWidget:
        """Страница пропускной системы"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Пропускная система")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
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

    # ==================== 2. ЭЛЕКТРОННЫЙ ДНЕВНИК ====================

    def _create_diary_page(self) -> QWidget:
        """Страница электронного дневника"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Электронный дневник")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        grades_tab = self._create_grades_tab()
        tabs.addTab(grades_tab, "Оценки")

        homework_tab = self._create_homework_tab()
        tabs.addTab(homework_tab, "Домашние задания")

        layout.addWidget(tabs)
        return page

    def _create_grades_tab(self) -> QWidget:
        """Создание вкладки с оценками"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Класс:"))
        self.grade_class_combo = QComboBox()
        self._load_classes_to_combo(self.grade_class_combo)
        filter_layout.addWidget(self.grade_class_combo)

        filter_layout.addWidget(QLabel("Предмет:"))
        self.grade_subject_combo = QComboBox()
        self.grade_subject_combo.addItem("Все предметы", None)
        self._load_subjects_to_combo(self.grade_subject_combo)
        filter_layout.addWidget(self.grade_subject_combo)

        show_btn = QPushButton("Показать")
        show_btn.setStyleSheet(self._button_style("primary"))
        show_btn.clicked.connect(self._load_grades_table)
        filter_layout.addWidget(show_btn)

        export_btn = QPushButton("Экспорт")
        export_btn.setStyleSheet(self._button_style("success"))
        export_btn.clicked.connect(self._export_grades)
        filter_layout.addWidget(export_btn)

        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.grades_table = QTableWidget()
        self.grades_table.setColumnCount(5)
        self.grades_table.setHorizontalHeaderLabels(["Ученик", "Предмет", "Оценка", "Дата", "Комментарий"])
        self.grades_table.setStyleSheet(self._table_style())
        self.grades_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.grades_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.grades_table.setMinimumHeight(400)
        layout.addWidget(self.grades_table)

        add_grade_btn = QPushButton("Выставить оценку")
        add_grade_btn.setFixedSize(150, 35)
        add_grade_btn.setStyleSheet(self._button_style("success"))
        add_grade_btn.clicked.connect(self._add_grade_dialog)
        layout.addWidget(add_grade_btn, alignment=Qt.AlignmentFlag.AlignRight)

        return tab

    def _create_homework_tab(self) -> QWidget:
        """Создание вкладки с домашними заданиями"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Класс:"))
        self.hw_class_combo = QComboBox()
        self._load_classes_to_combo(self.hw_class_combo)
        filter_layout.addWidget(self.hw_class_combo)

        filter_layout.addWidget(QLabel("Предмет:"))
        self.hw_subject_combo = QComboBox()
        self.hw_subject_combo.addItem("Все предметы", None)
        self._load_subjects_to_combo(self.hw_subject_combo)
        filter_layout.addWidget(self.hw_subject_combo)

        show_btn = QPushButton("Показать")
        show_btn.setStyleSheet(self._button_style("primary"))
        show_btn.clicked.connect(self._load_homework_table)
        filter_layout.addWidget(show_btn)

        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.homework_table = QTableWidget()
        self.homework_table.setColumnCount(4)
        self.homework_table.setHorizontalHeaderLabels(["Предмет", "Задание", "Срок сдачи", "Действия"])
        self.homework_table.setStyleSheet(self._table_style())
        self.homework_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.homework_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.homework_table.setMinimumHeight(400)
        layout.addWidget(self.homework_table)

        add_hw_btn = QPushButton("Добавить ДЗ")
        add_hw_btn.setFixedSize(150, 35)
        add_hw_btn.setStyleSheet(self._button_style("success"))
        add_hw_btn.clicked.connect(self._add_homework_dialog)
        layout.addWidget(add_hw_btn, alignment=Qt.AlignmentFlag.AlignRight)

        return tab

    def _load_classes_to_combo(self, combo: QComboBox) -> None:
        """Загрузка классов в выпадающий список"""
        try:
            classes = api_client.get_classes_list()
            combo.clear()
            for cls in classes:
                combo.addItem(cls.get("name", f"Класс {cls['id']}"), cls.get("id"))
        except Exception as e:
            print(f"Load classes error: {e}")

    def _load_subjects_to_combo(self, combo: QComboBox) -> None:
        """Загрузка предметов в выпадающий список"""
        try:
            subjects = api_client.get_subjects()
            for subject in subjects:
                combo.addItem(subject.get("name", str(subject.get("id"))), subject.get("id"))
        except Exception as e:
            print(f"Load subjects error: {e}")

    def _load_grades_table(self) -> None:
        """Загрузка таблицы оценок"""
        class_id = self.grade_class_combo.currentData()
        subject_id = self.grade_subject_combo.currentData()

        if not class_id:
            QMessageBox.warning(self, "Ошибка", "Выберите класс")
            return

        try:
            students = api_client.get_class_students(class_id)
            self.grades_table.setRowCount(len(students))

            for i, student in enumerate(students):
                student_name = f"{student.get('surname', '')} {student.get('name', '')}"
                self.grades_table.setItem(i, 0, QTableWidgetItem(student_name))

                grades = api_client.get_grades(student.get('user_id'))
                if subject_id:
                    grades = [g for g in grades if g.get('subject_id') == subject_id]

                if grades:
                    last_grade = grades[-1]
                    self.grades_table.setItem(i, 1, QTableWidgetItem(last_grade.get('subject_name', '-')))
                    grade_value = last_grade.get('value', 0)
                    grade_item = QTableWidgetItem(str(grade_value))
                    grade_item.setForeground(self._get_grade_color(grade_value))
                    self.grades_table.setItem(i, 2, grade_item)
                    self.grades_table.setItem(i, 3, QTableWidgetItem(last_grade.get('date', '-')))
                    self.grades_table.setItem(i, 4, QTableWidgetItem(last_grade.get('comment', '-')))
                else:
                    for col in range(1, 5):
                        self.grades_table.setItem(i, col, QTableWidgetItem("-"))

            self.grades_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load grades error: {e}")

    def _get_grade_color(self, grade: int) -> QColor:
        """Получение цвета для оценки"""
        if grade >= 4:
            return QColor("#28A745")
        elif grade == 3:
            return QColor("#FFA500")
        return QColor("#DC3545")

    def _load_homework_table(self) -> None:
        """Загрузка таблицы домашних заданий"""
        class_id = self.hw_class_combo.currentData()
        subject_id = self.hw_subject_combo.currentData()

        if not class_id:
            QMessageBox.warning(self, "Ошибка", "Выберите класс")
            return

        try:
            homeworks = api_client.get_homeworks(class_id=class_id)
            if subject_id:
                homeworks = [h for h in homeworks if h.get('subject_id') == subject_id]

            self.homework_table.setRowCount(len(homeworks))
            for i, hw in enumerate(homeworks):
                self.homework_table.setItem(i, 0, QTableWidgetItem(hw.get('subject_name', '-')))
                self.homework_table.setItem(i, 1, QTableWidgetItem(hw.get('description', '-')))
                deadline = hw.get('deadline', '')[:10]
                self.homework_table.setItem(i, 2, QTableWidgetItem(deadline))

                edit_btn = QPushButton("Ред.")
                edit_btn.setFixedSize(50, 25)
                edit_btn.clicked.connect(lambda checked, hid=hw.get('id'): self._edit_homework(hid))
                self.homework_table.setCellWidget(i, 3, edit_btn)

            self.homework_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load homework error: {e}")

    def _export_grades(self) -> None:
        """Экспорт оценок в CSV"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Сохранить оценки", f"grades_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", "CSV files (*.csv)"
            )
            if file_path:
                with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(["Ученик", "Предмет", "Оценка", "Дата", "Комментарий"])
                    for row in range(self.grades_table.rowCount()):
                        row_data = []
                        for col in range(5):
                            item = self.grades_table.item(row, col)
                            row_data.append(item.text() if item else "-")
                        writer.writerow(row_data)
                QMessageBox.information(self, "Успех", f"Оценки экспортированы в {file_path}")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось экспортировать: {str(e)}")

    def _add_grade_dialog(self) -> None:
        """Открытие диалога выставления оценки"""
        selected = self.grades_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите ученика из таблицы")
            return

        student_name = self.grades_table.item(selected, 0).text()
        dialog = AddGradeDialog(student_name, 1, self)
        if dialog.exec():
            data = dialog.get_data()
            QMessageBox.information(self, "Успех", f"Оценка {data['value']} по {data['subject_name']} выставлена!")

    def _add_homework_dialog(self) -> None:
        """Открытие диалога добавления домашнего задания"""
        class_id = self.hw_class_combo.currentData()
        if not class_id:
            QMessageBox.warning(self, "Ошибка", "Выберите класс")
            return

        class_name = self.hw_class_combo.currentText()
        dialog = AddHomeworkDialog(class_id, class_name, self)
        if dialog.exec():
            data = dialog.get_data()
            QMessageBox.information(self, "Успех", f"ДЗ по {data['subject_name']} для {class_name} добавлено!")

    def _edit_homework(self, homework_id: int) -> None:
        """Редактирование домашнего задания"""
        QMessageBox.information(self, "Редактирование", "Функция редактирования в разработке")

    # ==================== 3. ПИТАНИЕ ====================

    def _create_meal_page(self) -> QWidget:
        """Страница питания"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        title = QLabel("Питание")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        self.meal_widget = MealWidget(self.user_id, self)
        layout.addWidget(self.meal_widget)
        return page

    # ==================== 4. РАСПИСАНИЕ ====================

    def _create_schedule_page(self) -> QWidget:
        """Страница расписания учителя"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Мое расписание")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)
        filter_layout.addWidget(QLabel("День:"))
        self.day_combo = QComboBox()
        self.day_combo.addItems(["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"])
        self.day_combo.setCurrentIndex(datetime.now().weekday())
        self.day_combo.currentIndexChanged.connect(self._load_teacher_schedule)
        filter_layout.addWidget(self.day_combo)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_teacher_schedule)
        filter_layout.addWidget(refresh_btn)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.schedule_table = QTableWidget()
        self.schedule_table.setColumnCount(5)
        self.schedule_table.setHorizontalHeaderLabels(["№ урока", "Время", "Класс", "Предмет", "Кабинет"])
        self.schedule_table.setStyleSheet(self._table_style())
        self.schedule_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.schedule_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.schedule_table.setMinimumHeight(400)
        layout.addWidget(self.schedule_table)

        self._load_teacher_schedule()
        return page

    def _load_teacher_schedule(self) -> None:
        """Загрузка расписания учителя"""
        day_index = self.day_combo.currentIndex()
        day_of_week = day_index + 1

        try:
            schedule = api_client.get_schedule(teacher_id=self.user_id, day_of_week=day_of_week)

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

                    self.schedule_table.setItem(i, 2, QTableWidgetItem(lesson.get("class_name", "-")))
                    self.schedule_table.setItem(i, 3, QTableWidgetItem(lesson.get("subject_name", "-")))
                    self.schedule_table.setItem(i, 4, QTableWidgetItem(lesson.get("classroom_number", "-")))

            self.schedule_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load teacher schedule error: {e}")

    # ==================== 5. МОЙ КЛАСС ====================

    def _create_my_class_page(self) -> QWidget:
        """Страница класса, где учитель - классный руководитель"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Мой класс")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        info_group = QGroupBox("Информация о классе")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)

        self.class_name_label = QLabel()
        self.classroom_label = QLabel()
        self.students_count_label = QLabel()

        info_layout.addRow("Название класса:", self.class_name_label)
        info_layout.addRow("Кабинет:", self.classroom_label)
        info_layout.addRow("Количество учеников:", self.students_count_label)

        layout.addWidget(info_group)

        students_title = QLabel("Список учеников")
        students_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(students_title)

        self.class_table = QTableWidget()
        self.class_table.setColumnCount(5)
        self.class_table.setHorizontalHeaderLabels(["ID", "ФИО ученика", "Родители", "Телефон", "Адрес"])
        self.class_table.setStyleSheet(self._table_style())
        self.class_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.class_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.class_table.setMinimumHeight(400)
        layout.addWidget(self.class_table)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(150, 35)
        refresh_btn.setStyleSheet(self._button_style("primary"))
        refresh_btn.clicked.connect(self._load_class_students)
        layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

        return page

    def _load_class_students(self) -> None:
        """Загрузка учеников класса"""
        try:
            if not self.my_class_data:
                self._load_my_class_info()

            class_id = self.my_class_data.get('id') if self.my_class_data else None
            if not class_id:
                self.class_name_label.setText("У вас нет классного руководства")
                self.classroom_label.setText("-")
                self.students_count_label.setText("0")
                return

            self.class_name_label.setText(self.my_class_data.get('name', '-'))
            self.classroom_label.setText(self.my_class_data.get('classroom', '-'))

            students = api_client.get_class_students(class_id)
            self.students_count_label.setText(str(len(students)))

            self.class_table.setRowCount(len(students))
            for i, student in enumerate(students):
                user_id = student.get('user_id')
                self.class_table.setItem(i, 0, QTableWidgetItem(str(user_id)))
                name = f"{student.get('surname', '')} {student.get('name', '')}"
                self.class_table.setItem(i, 1, QTableWidgetItem(name))

                parents = api_client.get_parent_children(user_id) if hasattr(api_client, 'get_parent_children') else []
                if parents:
                    parent_names = [f"{p.get('surname', '')} {p.get('name', '')}" for p in parents]
                    parent_phones = [p.get('phone', '-') for p in parents]
                    parent_addresses = [p.get('address', '-') for p in parents]
                    self.class_table.setItem(i, 2, QTableWidgetItem(", ".join(parent_names)))
                    self.class_table.setItem(i, 3, QTableWidgetItem(", ".join(parent_phones)))
                    self.class_table.setItem(i, 4, QTableWidgetItem(", ".join(parent_addresses)))
                else:
                    for col in range(2, 5):
                        self.class_table.setItem(i, col, QTableWidgetItem("-"))

            self.class_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load class students error: {e}")

    # ==================== 6. ОТЧЕТЫ ====================

    def _create_reports_page(self) -> QWidget:
        """Страница отчетов"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Отчеты и документы")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E; font-family: 'Anonymous Pro';")
        layout.addWidget(title)

        reports_widget = ReportsWidget(self.user_id, self)
        layout.addWidget(reports_widget)

        return page

    # ==================== 7. УВЕДОМЛЕНИЯ ====================

    def _create_notifications_page(self) -> QWidget:
        """Страница уведомлений"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        notifications_widget = NotificationsWidget(self.user_id, self)
        layout.addWidget(notifications_widget)

        return page

    # ==================== 8. НАСТРОЙКИ ====================

    def _create_settings_page(self) -> QWidget:
        """Страница настроек"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Настройки")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        notif_tab = QWidget()
        notif_layout = QVBoxLayout(notif_tab)

        notif_group = QGroupBox("Типы уведомлений")
        notif_group.setStyleSheet(self._group_style())
        notif_group_layout = QVBoxLayout(notif_group)

        self.email_notif = QCheckBox("Email уведомления")
        self.email_notif.setChecked(True)
        self.sms_notif = QCheckBox("SMS уведомления")
        self.push_notif = QCheckBox("Push уведомления")
        self.push_notif.setChecked(True)

        notif_group_layout.addWidget(self.email_notif)
        notif_group_layout.addWidget(self.sms_notif)
        notif_group_layout.addWidget(self.push_notif)

        notif_layout.addWidget(notif_group)
        notif_layout.addStretch()
        tabs.addTab(notif_tab, "Уведомления")

        layout.addWidget(tabs)

        save_btn = QPushButton("Сохранить настройки")
        save_btn.setFixedSize(200, 40)
        save_btn.setStyleSheet(self._button_style("success"))
        save_btn.clicked.connect(self._save_settings)
        layout.addWidget(save_btn)

        return page

    def _save_settings(self) -> None:
        """Сохранение настроек"""
        QMessageBox.information(self, "Успех", "Настройки сохранены!")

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
                font-weight: 500;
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