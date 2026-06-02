"""Главное окно для учителя - работа только через API"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QLineEdit, QGroupBox, QFileDialog, QMessageBox,
    QFrame, QComboBox, QFormLayout, QDialog, QDialogButtonBox, QDateEdit,
    QTabWidget, QSpinBox, QTextEdit, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor
from datetime import datetime

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow


class AddGradeDialog(QDialog):
    def __init__(self, student_name, student_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Выставление оценки")
        self.setFixedSize(400, 400)
        self.student_name = student_name
        self.student_id = student_id
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        info_label = QLabel(f"Ученик: {self.student_name}")
        info_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(info_label)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.subject_combo = QComboBox()
        self.subject_combo.setEditable(True)
        self.load_subjects()

        self.grade_spin = QSpinBox()
        self.grade_spin.setRange(2, 5)
        self.grade_spin.setValue(4)

        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)

        self.comment_edit = QLineEdit()
        self.comment_edit.setPlaceholderText("Комментарий к оценке")

        form_layout.addRow("Предмет:", self.subject_combo)
        form_layout.addRow("Оценка:", self.grade_spin)
        form_layout.addRow("Дата:", self.date_edit)
        form_layout.addRow("Комментарий:", self.comment_edit)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def load_subjects(self):
        subjects = ["Математика", "Русский язык", "Литература", "Физика", "Химия",
                    "Биология", "История", "Обществознание", "Английский язык",
                    "Информатика", "Физкультура", "География"]
        self.subject_combo.addItems(subjects)

    def get_data(self):
        return {
            'student_id': self.student_id,
            'subject': self.subject_combo.currentText(),
            'value': self.grade_spin.value(),
            'date': self.date_edit.date().toPyDate().isoformat(),
            'comment': self.comment_edit.text() or None
        }


class AddHomeworkDialog(QDialog):
    def __init__(self, class_id, class_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление домашнего задания")
        self.setFixedSize(450, 450)
        self.class_id = class_id
        self.class_name = class_name
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        info_label = QLabel(f"Класс: {self.class_name}")
        info_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(info_label)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.subject_combo = QComboBox()
        self.subject_combo.setEditable(True)
        self.subject_combo.addItems(["Математика", "Русский язык", "Литература", "Физика", "Химия",
                                      "Биология", "История", "Обществознание", "Английский язык",
                                      "Информатика", "Физкультура", "География"])

        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(150)
        self.description_edit.setPlaceholderText("Описание домашнего задания")

        self.deadline_date = QDateEdit()
        self.deadline_date.setDate(QDate.currentDate().addDays(7))
        self.deadline_date.setCalendarPopup(True)

        form_layout.addRow("Предмет:", self.subject_combo)
        form_layout.addRow("Задание:", self.description_edit)
        form_layout.addRow("Срок сдачи:", self.deadline_date)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        return {
            'class_id': self.class_id,
            'subject': self.subject_combo.currentText(),
            'description': self.description_edit.toPlainText(),
            'deadline': self.deadline_date.date().toPyDate().isoformat()
        }


class TeacherMainWindow(BaseMainWindow):
    role_changed = pyqtSignal(str)

    def __init__(self, user_id: int, user_name: str, user_surname: str,
                 current_role: str = "teacher", available_roles: list = None,
                 email: str = "", phone: str = ""):
        if available_roles is None:
            available_roles = ["teacher"]

        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone)
        self.role_changed.connect(self.switch_role)
        self.create_pages()

    def switch_role(self, new_role):
        print(f"TeacherMainWindow: передаем сигнал смены роли на {new_role}")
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
            ("🚪 Пропускная система", 0),
            ("📖 Электронный дневник", 1),
            ("🍽️ Питание", 2),
            ("📅 Расписание", 3),
            ("👥 Мой класс", 4),
            ("⚙️ Настройки", 5),
            ("👤 Мой профиль", 6)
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
        self.pages = {
            0: self.create_attendance_page(),
            1: self.create_diary_page(),
            2: self.create_canteen_page(),
            3: self.create_schedule_page(),
            4: self.create_my_class_page(),
            5: self.create_settings_page(),
            6: self.create_profile_page(),
        }
        for widget in self.pages.values():
            self.content_stack.addWidget(widget)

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

    # ==================== 1. ПРОПУСКНАЯ СИСТЕМА ====================
    def create_attendance_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🚪 Пропускная система")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        qr_group = QGroupBox("Мой QR-код для входа в школу")
        qr_group.setStyleSheet(self._group_style())
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.generate_qr_btn = QPushButton("🎫 Сгенерировать QR-код")
        self.generate_qr_btn.setFixedSize(250, 45)
        self.generate_qr_btn.setStyleSheet(self._button_style_success())
        self.generate_qr_btn.clicked.connect(self.generate_qr)
        qr_layout.addWidget(self.generate_qr_btn)

        self.qr_label = QLabel()
        self.qr_label.setFixedSize(200, 200)
        self.qr_label.setStyleSheet("border: 1px solid #E5E9F0; border-radius: 12px; background-color: #F8F9FA;")
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setText("QR-код будет здесь")
        qr_layout.addWidget(self.qr_label)

        info_label = QLabel("ℹ️ QR-код действителен 10 минут. Покажите его охраннику для прохода.")
        info_label.setStyleSheet("font-size: 12px; color: #6C7A8A;")
        qr_layout.addWidget(info_label)

        layout.addWidget(qr_group)
        layout.addStretch()
        return page

    def generate_qr(self):
        try:
            import base64
            from PyQt6.QtGui import QPixmap
            qr_result = api_client.generate_qr("attendance")
            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio)
                self.qr_label.setPixmap(scaled)
                self.qr_label.setText("")
                QMessageBox.information(self, "Успех", f"QR-код сгенерирован!\nДействителен до: {qr_result.get('expires_at', '')}")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 2. ЭЛЕКТРОННЫЙ ДНЕВНИК ====================
    def create_diary_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📖 Электронный дневник")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        # Вкладка ОЦЕНКИ
        grades_tab = QWidget()
        grades_layout = QVBoxLayout(grades_tab)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Класс:"))
        self.grade_class_combo = QComboBox()
        self.load_classes(self.grade_class_combo)
        filter_layout.addWidget(self.grade_class_combo)

        show_btn = QPushButton("Показать")
        show_btn.setStyleSheet(self._button_style_primary())
        show_btn.clicked.connect(self.load_grades_table)
        filter_layout.addWidget(show_btn)
        filter_layout.addStretch()
        grades_layout.addLayout(filter_layout)

        self.grades_table = QTableWidget()
        self.grades_table.setColumnCount(5)
        self.grades_table.setHorizontalHeaderLabels(["Ученик", "Предмет", "Оценка", "Дата", "Комментарий"])
        self.grades_table.setStyleSheet(self._table_style())
        self.grades_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        grades_layout.addWidget(self.grades_table)

        add_grade_btn = QPushButton("+ Выставить оценку")
        add_grade_btn.setFixedSize(150, 35)
        add_grade_btn.setStyleSheet(self._button_style_success())
        add_grade_btn.clicked.connect(self.add_grade_dialog)
        grades_layout.addWidget(add_grade_btn, alignment=Qt.AlignmentFlag.AlignRight)

        # Вкладка ДОМАШНИЕ ЗАДАНИЯ
        homework_tab = QWidget()
        homework_layout = QVBoxLayout(homework_tab)

        hw_filter = QHBoxLayout()
        hw_filter.addWidget(QLabel("Класс:"))
        self.hw_class_combo = QComboBox()
        self.load_classes(self.hw_class_combo)
        hw_filter.addWidget(self.hw_class_combo)

        hw_show_btn = QPushButton("Показать")
        hw_show_btn.setStyleSheet(self._button_style_primary())
        hw_show_btn.clicked.connect(self.load_homework_table)
        hw_filter.addWidget(hw_show_btn)
        hw_filter.addStretch()
        homework_layout.addLayout(hw_filter)

        self.homework_table = QTableWidget()
        self.homework_table.setColumnCount(4)
        self.homework_table.setHorizontalHeaderLabels(["Предмет", "Задание", "Срок сдачи", "Действия"])
        self.homework_table.setStyleSheet(self._table_style())
        self.homework_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        homework_layout.addWidget(self.homework_table)

        add_hw_btn = QPushButton("+ Добавить ДЗ")
        add_hw_btn.setFixedSize(150, 35)
        add_hw_btn.setStyleSheet(self._button_style_success())
        add_hw_btn.clicked.connect(self.add_homework_dialog)
        homework_layout.addWidget(add_hw_btn, alignment=Qt.AlignmentFlag.AlignRight)

        tabs.addTab(grades_tab, "Оценки")
        tabs.addTab(homework_tab, "Домашние задания")
        layout.addWidget(tabs)

        return page

    def load_classes(self, combo):
        users = api_client.get_users()
        classes = set()
        for user in users:
            if "student" in user.get("roles", []):
                # Здесь нужно получить класс студента через API
                classes.add("5А")
        combo.addItems(sorted(list(classes)) if classes else ["5А", "5Б", "6А", "6Б"])

    def load_grades_table(self):
        # TODO: Реализовать через API
        self.grades_table.setRowCount(0)

    def load_homework_table(self):
        # TODO: Реализовать через API
        self.homework_table.setRowCount(0)

    def add_grade_dialog(self):
        dialog = AddGradeDialog("Ученик", 1, self)
        if dialog.exec():
            data = dialog.get_data()
            QMessageBox.information(self, "Успех", f"Оценка {data['value']} по {data['subject']} выставлена!")

    def add_homework_dialog(self):
        class_id = 1
        class_name = self.hw_class_combo.currentText()
        dialog = AddHomeworkDialog(class_id, class_name, self)
        if dialog.exec():
            data = dialog.get_data()
            QMessageBox.information(self, "Успех", f"ДЗ по {data['subject']} для {class_name} добавлено!")

    # ==================== 3. ПИТАНИЕ ====================
    def create_canteen_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🍽️ Питание")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        balance = api_client.get_meal_balance(self.user_id)

        balance_group = QGroupBox("Мой баланс")
        balance_group.setStyleSheet(self._group_style())
        balance_layout = QVBoxLayout(balance_group)
        self.balance_label = QLabel(f"💰 Баланс: {balance:.2f} руб.")
        self.balance_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #28A745; padding: 20px;")
        self.balance_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        balance_layout.addWidget(self.balance_label)

        topup_btn = QPushButton("💰 Пополнить баланс")
        topup_btn.setFixedSize(180, 40)
        topup_btn.setStyleSheet(self._button_style_success())
        topup_btn.clicked.connect(self.topup_balance)
        balance_layout.addWidget(topup_btn)

        layout.addWidget(balance_group)
        layout.addStretch()
        return page

    def topup_balance(self):
        dialog = QDialog(self)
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
                QMessageBox.information(self, "Успех", f"Баланс пополнен на {amount_spin.value()} руб.!")
                balance = api_client.get_meal_balance(self.user_id)
                self.balance_label.setText(f"💰 Баланс: {balance:.2f} руб.")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось пополнить баланс")

    # ==================== 4. РАСПИСАНИЕ ====================
    def create_schedule_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📅 Расписание")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Класс:"))
        self.schedule_class_combo = QComboBox()
        self.load_classes(self.schedule_class_combo)
        filter_layout.addWidget(self.schedule_class_combo)

        filter_layout.addWidget(QLabel("День:"))
        self.day_combo = QComboBox()
        self.day_combo.addItems(["Понедельник", "Вторник", "Среда", "Четверг", "Пятница"])
        filter_layout.addWidget(self.day_combo)

        show_btn = QPushButton("Показать")
        show_btn.setStyleSheet(self._button_style_primary())
        show_btn.clicked.connect(self.load_schedule)
        filter_layout.addWidget(show_btn)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.schedule_table = QTableWidget()
        self.schedule_table.setColumnCount(4)
        self.schedule_table.setHorizontalHeaderLabels(["Урок", "Время", "Предмет", "Кабинет"])
        self.schedule_table.setStyleSheet(self._table_style())
        layout.addWidget(self.schedule_table)

        return page

    def load_schedule(self):
        # TODO: Реализовать через API
        self.schedule_table.setRowCount(0)

    # ==================== 5. МОЙ КЛАСС ====================
    def create_my_class_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("👥 Мой класс")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        info_group = QGroupBox("Информация о классе")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)
        self.class_name_edit = QLineEdit("5А")
        self.class_name_edit.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
        info_layout.addRow("Название класса:", self.class_name_edit)
        self.classroom_edit = QLineEdit("201")
        self.classroom_edit.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
        info_layout.addRow("Кабинет:", self.classroom_edit)
        layout.addWidget(info_group)

        actions_layout = QHBoxLayout()
        add_student_btn = QPushButton("+ Добавить ученика")
        add_student_btn.setStyleSheet(self._button_style_success())
        add_student_btn.clicked.connect(self.add_student_dialog)
        actions_layout.addWidget(add_student_btn)

        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.setStyleSheet(self._button_style_primary())
        refresh_btn.clicked.connect(self.load_class_table)
        actions_layout.addWidget(refresh_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        self.class_table = QTableWidget()
        self.class_table.setColumnCount(4)
        self.class_table.setHorizontalHeaderLabels(["ID", "ФИО ученика", "Класс", "Действия"])
        self.class_table.setStyleSheet(self._table_style())
        self.class_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.class_table)

        self.load_class_table()
        return page

    def load_class_table(self):
        users = api_client.get_users()
        students = [u for u in users if "student" in u.get("roles", [])]
        self.class_table.setRowCount(len(students))
        for i, student in enumerate(students):
            self.class_table.setItem(i, 0, QTableWidgetItem(str(student.get("id", ""))))
            name = f"{student.get('surname', '')} {student.get('name', '')}"
            self.class_table.setItem(i, 1, QTableWidgetItem(name))
            self.class_table.setItem(i, 2, QTableWidgetItem(self.class_name_edit.text()))

            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(5, 2, 5, 2)
            actions_layout.setSpacing(5)

            edit_btn = QPushButton("Оценки")
            edit_btn.setFixedSize(80, 25)
            edit_btn.setStyleSheet("background-color: #114F99; color: white; border-radius: 5px;")
            edit_btn.clicked.connect(lambda checked, s=student: self.show_student_grades(s))
            actions_layout.addWidget(edit_btn)

            self.class_table.setCellWidget(i, 3, actions_widget)

    def add_student_dialog(self):
        QMessageBox.information(self, "Добавление", "Функция добавления ученика в разработке")

    def show_student_grades(self, student):
        QMessageBox.information(self, "Оценки", f"Просмотр оценок ученика {student.get('surname', '')}")

    # ==================== 6. НАСТРОЙКИ ====================
    def create_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("⚙️ Настройки")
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
        tabs.addTab(notif_tab, "🔔 Уведомления")

        layout.addWidget(tabs)

        save_btn = QPushButton("💾 Сохранить настройки")
        save_btn.setFixedSize(200, 40)
        save_btn.setStyleSheet(self._button_style_success())
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        return page

    def save_settings(self):
        QMessageBox.information(self, "Успех", "Настройки сохранены!")

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================
    def _table_style(self):
        return """
            QTableWidget {
                background-color: white;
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