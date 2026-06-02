"""Главное окно для родителя - работа только через API"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QComboBox, QPushButton, QScrollArea, QFrame, QMessageBox,
    QGroupBox, QFormLayout, QSpinBox, QDialog, QDialogButtonBox, QGridLayout,
    QProgressBar, QTabWidget, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow


class ParentTopUpDialog(QDialog):
    def __init__(self, child_name, current_balance, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Пополнение баланса - {child_name}")
        self.setFixedSize(400, 300)
        self.child_name = child_name
        self.current_balance = current_balance
        self.setup_ui()

    def setup_ui(self):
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

    def get_data(self):
        return {'amount': self.amount_spin.value(), 'payment_method': self.payment_method.currentText()}


class ParentMainWindow(BaseMainWindow):
    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="parent", available_roles=None, email="", phone=""):
        if available_roles is None:
            available_roles = ["parent"]
        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone)
        self.role_changed.connect(self.switch_role)
        self.children = self.load_children()
        self.create_pages()

    def switch_role(self, new_role):
        print(f"ParentMainWindow: передаем сигнал смены роли на {new_role}")
        self.role_changed.emit(new_role)

    def load_children(self):
        # TODO: Получать детей родителя через API
        return [{"id": 1, "surname": "Иванов", "name": "Алексей", "class": "5А"}]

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
            ("📖 Дневник", 0),
            ("📅 Расписание", 1),
            ("🍽️ Питание", 2),
            ("📚 Библиотека", 3),
            ("🚪 Посещаемость", 4),
            ("📊 Успеваемость", 5),
            ("🏠 Домашние задания", 6),
            ("⚙️ Настройки", 7),
            ("🔔 Уведомления", 8),
            ("👤 Мой профиль", 9)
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
            0: self.create_diary_page(),
            1: self.create_schedule_page(),
            2: self.create_meal_page(),
            3: self.create_library_page(),
            4: self.create_attendance_page(),
            5: self.create_progress_page(),
            6: self.create_homework_page(),
            7: self.create_settings_page(),
            8: self.create_notifications_page(),
            9: self.create_profile_page(),
        }
        for w in self.pages.values():
            self.content_stack.addWidget(w)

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

    # ==================== 1. ДНЕВНИК ====================
    def create_diary_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📖 Дневник")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.child_combo = QComboBox()
        for c in self.children:
            self.child_combo.addItem(f"{c['surname']} {c['name']} ({c['class']})", c["id"])
        self.child_combo.currentIndexChanged.connect(self.load_grades)
        child_layout.addWidget(self.child_combo)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        self.grade_table = QTableWidget()
        self.grade_table.setColumnCount(4)
        self.grade_table.setHorizontalHeaderLabels(["Предмет", "Оценка", "Дата", "Учитель"])
        self.grade_table.setStyleSheet(self._table_style())
        layout.addWidget(self.grade_table)

        return page

    def load_grades(self):
        child_id = self.child_combo.currentData()
        grades = api_client.get_grades(child_id)
        self.grade_table.setRowCount(len(grades))
        total = 0
        for i, g in enumerate(grades):
            self.grade_table.setItem(i, 0, QTableWidgetItem(g.get("subject_name", "")))
            grade_value = g.get("value", 0)
            grade_item = QTableWidgetItem(str(grade_value))
            if grade_value >= 4:
                grade_item.setForeground(QColor("#28A745"))
            elif grade_value == 3:
                grade_item.setForeground(QColor("#FFA500"))
            else:
                grade_item.setForeground(QColor("#DC3545"))
            self.grade_table.setItem(i, 1, grade_item)
            self.grade_table.setItem(i, 2, QTableWidgetItem(g.get("date", "")))
            self.grade_table.setItem(i, 3, QTableWidgetItem(g.get("teacher_name", "")))
            total += grade_value

    # ==================== 2. РАСПИСАНИЕ ====================
    def create_schedule_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📅 Расписание")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.schedule_child = QComboBox()
        for c in self.children:
            self.schedule_child.addItem(f"{c['surname']} {c['name']}", c["id"])
        child_layout.addWidget(self.schedule_child)
        child_layout.addWidget(QLabel("День:"))
        self.day_combo = QComboBox()
        self.day_combo.addItems(["Понедельник", "Вторник", "Среда", "Четверг", "Пятница"])
        child_layout.addWidget(self.day_combo)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        self.schedule_table = QTableWidget()
        self.schedule_table.setColumnCount(4)
        self.schedule_table.setHorizontalHeaderLabels(["Урок", "Время", "Предмет", "Кабинет"])
        self.schedule_table.setStyleSheet(self._table_style())
        layout.addWidget(self.schedule_table)

        return page

    # ==================== 3. ПИТАНИЕ ====================
    def create_meal_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🍽️ Питание")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.meal_child = QComboBox()
        for c in self.children:
            self.meal_child.addItem(f"{c['surname']} {c['name']}", c["id"])
        self.meal_child.currentIndexChanged.connect(self.load_meal_balance)
        child_layout.addWidget(self.meal_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        self.balance_label = QLabel()
        self.balance_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #28A745;")
        layout.addWidget(self.balance_label)

        topup_btn = QPushButton("💰 Пополнить баланс")
        topup_btn.clicked.connect(self.topup_balance)
        layout.addWidget(topup_btn)

        self.load_meal_balance()
        return page

    def load_meal_balance(self):
        child_id = self.meal_child.currentData()
        balance = api_client.get_meal_balance(child_id)
        child = next((c for c in self.children if c["id"] == child_id), None)
        name = f"{child['surname']} {child['name']}" if child else ""
        self.balance_label.setText(f"Баланс {name}: {balance:.2f} руб.")

    def topup_balance(self):
        child_id = self.meal_child.currentData()
        child = next((c for c in self.children if c["id"] == child_id), None)
        current = api_client.get_meal_balance(child_id)
        dialog = ParentTopUpDialog(f"{child['surname']} {child['name']}", current, self)
        if dialog.exec():
            data = dialog.get_data()
            if api_client.topup_meal(child_id, data['amount']):
                QMessageBox.information(self, "Успех", f"Баланс пополнен на {data['amount']} руб.!")
                self.load_meal_balance()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось пополнить баланс")

    # ==================== 4. БИБЛИОТЕКА ====================
    def create_library_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📚 Библиотека")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.lib_child = QComboBox()
        for c in self.children:
            self.lib_child.addItem(f"{c['surname']} {c['name']}", c["id"])
        self.lib_child.currentIndexChanged.connect(self.load_library_books)
        child_layout.addWidget(self.lib_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        self.books_table = QTableWidget()
        self.books_table.setColumnCount(4)
        self.books_table.setHorizontalHeaderLabels(["Книга", "Автор", "Дата выдачи", "Срок возврата"])
        self.books_table.setStyleSheet(self._table_style())
        layout.addWidget(self.books_table)

        self.load_library_books()
        return page

    def load_library_books(self):
        child_id = self.lib_child.currentData()
        books = api_client.get_my_books(child_id)
        self.books_table.setRowCount(len(books))
        for i, b in enumerate(books):
            self.books_table.setItem(i, 0, QTableWidgetItem(b.get("book_title", "")))
            self.books_table.setItem(i, 1, QTableWidgetItem(b.get("book_author", "")))
            self.books_table.setItem(i, 2, QTableWidgetItem(b.get("issued_at", "")))
            self.books_table.setItem(i, 3, QTableWidgetItem(b.get("deadline", "")))

    # ==================== 5. ПОСЕЩАЕМОСТЬ ====================
    def create_attendance_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🚪 Посещаемость")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.att_child = QComboBox()
        for c in self.children:
            self.att_child.addItem(f"{c['surname']} {c['name']}", c["id"])
        child_layout.addWidget(self.att_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        self.att_table = QTableWidget()
        self.att_table.setColumnCount(3)
        self.att_table.setHorizontalHeaderLabels(["Дата", "Событие", "Примечание"])
        self.att_table.setStyleSheet(self._table_style())
        layout.addWidget(self.att_table)

        return page

    # ==================== 6. УСПЕВАЕМОСТЬ ====================
    def create_progress_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📊 Успеваемость")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.progress_child = QComboBox()
        for c in self.children:
            self.progress_child.addItem(f"{c['surname']} {c['name']}", c["id"])
        self.progress_child.currentIndexChanged.connect(self.load_progress)
        child_layout.addWidget(self.progress_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        self.subject_table = QTableWidget()
        self.subject_table.setColumnCount(3)
        self.subject_table.setHorizontalHeaderLabels(["Предмет", "Средний балл", "Рекомендация"])
        self.subject_table.setStyleSheet(self._table_style())
        layout.addWidget(self.subject_table)

        return page

    def load_progress(self):
        # TODO: Получать через API
        self.subject_table.setRowCount(0)

    # ==================== 7. ДОМАШНИЕ ЗАДАНИЯ ====================
    def create_homework_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🏠 Домашние задания")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        child_layout = QHBoxLayout()
        child_layout.addWidget(QLabel("Ребенок:"))
        self.hw_child = QComboBox()
        for c in self.children:
            self.hw_child.addItem(f"{c['surname']} {c['name']}", c["id"])
        child_layout.addWidget(self.hw_child)
        child_layout.addStretch()
        layout.addLayout(child_layout)

        self.hw_table = QTableWidget()
        self.hw_table.setColumnCount(4)
        self.hw_table.setHorizontalHeaderLabels(["Предмет", "Задание", "Срок сдачи", "Статус"])
        self.hw_table.setStyleSheet(self._table_style())
        layout.addWidget(self.hw_table)

        return page

    # ==================== 8. НАСТРОЙКИ ====================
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

        self.notif_grade = QCheckBox("📝 Уведомления об оценках")
        self.notif_meal = QCheckBox("🍽️ Уведомления о питании")
        self.notif_attendance = QCheckBox("🚪 Уведомления о посещаемости")
        self.notif_library = QCheckBox("📚 Уведомления о библиотеке")

        self.notif_grade.setChecked(True)
        self.notif_meal.setChecked(True)
        self.notif_attendance.setChecked(True)
        self.notif_library.setChecked(True)

        notif_group_layout.addWidget(self.notif_grade)
        notif_group_layout.addWidget(self.notif_meal)
        notif_group_layout.addWidget(self.notif_attendance)
        notif_group_layout.addWidget(self.notif_library)

        notif_layout.addWidget(notif_group)
        notif_layout.addStretch()
        tabs.addTab(notif_tab, "🔔 Уведомления")

        layout.addWidget(tabs)

        save_btn = QPushButton("💾 Сохранить настройки")
        save_btn.setFixedSize(200, 40)
        save_btn.setStyleSheet("background-color: #28A745; color: white; border-radius: 8px;")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        return page

    def save_settings(self):
        QMessageBox.information(self, "Успех", "Настройки сохранены!")

    # ==================== 9. УВЕДОМЛЕНИЯ ====================
    def create_notifications_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🔔 Уведомления")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.notif_widget = QWidget()
        self.notif_layout = QVBoxLayout(self.notif_widget)
        scroll.setWidget(self.notif_widget)
        layout.addWidget(scroll)

        self.load_notifications()
        return page

    def load_notifications(self):
        for i in reversed(range(self.notif_layout.count())):
            w = self.notif_layout.itemAt(i).widget()
            if w:
                w.deleteLater()

        notifications = api_client.get_notifications()
        for n in notifications:
            frame = QFrame()
            bg = "#E8F0FE" if not n.get("is_read", False) else "#F8F9FA"
            frame.setStyleSheet(f"background:{bg}; border-radius:10px; border:1px solid #E5E9F0;")
            frame.setMinimumHeight(70)
            frame_layout = QHBoxLayout(frame)
            frame_layout.addWidget(QLabel("📌"))
            text = QVBoxLayout()
            text.addWidget(QLabel(n.get("message", "")))
            text.addWidget(QLabel(n.get("created_at", "")))
            frame_layout.addLayout(text, stretch=1)
            self.notif_layout.addWidget(frame)
        self.notif_layout.addStretch()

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