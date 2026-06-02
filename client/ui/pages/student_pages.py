"""Главное окно для ученика - работа только через API"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QScrollArea, QFrame, QMessageBox, QGroupBox,
    QFormLayout, QSpinBox, QDialog, QDialogButtonBox, QComboBox, QGridLayout,
    QProgressBar, QTabWidget, QFileDialog, QLineEdit, QCheckBox, QDateEdit
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor, QPixmap, QBitmap, QPainter
from datetime import datetime
import base64

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow


class StudentMainWindow(BaseMainWindow):
    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="student", available_roles=None, email="", phone=""):
        if available_roles is None:
            available_roles = ["student"]
        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone)
        self.role_changed.connect(self.switch_role)
        self.create_pages()

    def switch_role(self, new_role):
        print(f"StudentMainWindow: передаем сигнал смены роли на {new_role}")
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
            ("📖 Мой дневник", 0),
            ("📅 Расписание", 1),
            ("🍽️ Питание", 2),
            ("📚 Библиотека", 3),
            ("🚪 Посещаемость", 4),
            ("🏠 Домашние задания", 5),
            ("🔔 Уведомления", 6),
            ("⚙️ Настройки", 7),
            ("👤 Мой профиль", 8)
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

    def create_pages(self):
        self.pages = {
            0: self.create_diary_page(),
            1: self.create_schedule_page(),
            2: self.create_meal_page(),
            3: self.create_library_page(),
            4: self.create_attendance_page(),
            5: self.create_homework_page(),
            6: self.create_notifications_page(),
            7: self.create_settings_page(),
            8: self.create_profile_page(),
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

    # ==================== 1. МОЙ ДНЕВНИК ====================
    def create_diary_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📖 Мой дневник")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        self.grade_table = QTableWidget()
        self.grade_table.setColumnCount(4)
        self.grade_table.setHorizontalHeaderLabels(["Предмет", "Оценка", "Дата", "Учитель"])
        self.grade_table.setStyleSheet(self._table_style())
        layout.addWidget(self.grade_table)

        self.avg_grade_label = QLabel()
        self.progress_bar = QProgressBar()
        stats_layout = QHBoxLayout()
        stats_layout.addWidget(self.avg_grade_label)
        stats_layout.addWidget(self.progress_bar)
        stats_layout.addStretch()
        layout.addLayout(stats_layout)

        self.load_grades()
        return page

    def load_grades(self):
        grades = api_client.get_grades(self.user_id)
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
        if grades:
            avg = total / len(grades)
            self.avg_grade_label.setText(f"📊 Средний балл: {avg:.2f}")
            self.progress_bar.setValue(int(avg / 5 * 100))

    # ==================== 2. РАСПИСАНИЕ ====================
    def create_schedule_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📅 Расписание уроков")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        day_layout = QHBoxLayout()
        day_layout.addWidget(QLabel("День:"))
        self.day_combo = QComboBox()
        self.day_combo.addItems(["Понедельник", "Вторник", "Среда", "Четверг", "Пятница"])
        self.day_combo.currentIndexChanged.connect(self.load_schedule)
        day_layout.addWidget(self.day_combo)
        day_layout.addStretch()
        layout.addLayout(day_layout)

        self.schedule_table = QTableWidget()
        self.schedule_table.setColumnCount(4)
        self.schedule_table.setHorizontalHeaderLabels(["Урок", "Время", "Предмет", "Кабинет"])
        self.schedule_table.setStyleSheet(self._table_style())
        layout.addWidget(self.schedule_table)

        self.load_schedule()
        return page

    def load_schedule(self):
        # TODO: Получать через API
        self.schedule_table.setRowCount(0)

    # ==================== 3. ПИТАНИЕ ====================
    def create_meal_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🍽️ Школьное питание")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        balance_group = QGroupBox("Мой баланс")
        balance_group.setStyleSheet(self._group_style())
        balance_layout = QVBoxLayout(balance_group)
        self.balance_label = QLabel()
        self.balance_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #28A745;")
        self.balance_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        balance_layout.addWidget(self.balance_label)

        actions = QHBoxLayout()
        topup_btn = QPushButton("💰 Пополнить баланс")
        topup_btn.clicked.connect(self.topup_balance)
        actions.addWidget(topup_btn)
        balance_layout.addLayout(actions)
        layout.addWidget(balance_group)

        menu_group = QGroupBox("Меню на сегодня")
        menu_group.setStyleSheet(self._group_style())
        menu_layout = QVBoxLayout(menu_group)
        menu_layout.addWidget(QLabel("Загрузка меню..."))
        layout.addWidget(menu_group)

        self.load_meal_balance()
        return page

    def load_meal_balance(self):
        balance = api_client.get_meal_balance(self.user_id)
        self.balance_label.setText(f"💰 Баланс: {balance:.2f} руб.")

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

        tabs = QTabWidget()
        my_books = QWidget()
        my_layout = QVBoxLayout(my_books)
        self.my_books_table = QTableWidget()
        self.my_books_table.setColumnCount(4)
        self.my_books_table.setHorizontalHeaderLabels(["Книга", "Автор", "Дата выдачи", "Срок возврата"])
        my_layout.addWidget(self.my_books_table)
        tabs.addTab(my_books, "📖 Мои книги")

        available = QWidget()
        avail_layout = QVBoxLayout(available)
        self.avail_table = QTableWidget()
        self.avail_table.setColumnCount(3)
        self.avail_table.setHorizontalHeaderLabels(["Книга", "Автор", "Доступность"])
        avail_layout.addWidget(self.avail_table)
        tabs.addTab(available, "✨ Доступные книги")

        layout.addWidget(tabs)
        self.load_library()
        return page

    def load_library(self):
        my_books = api_client.get_my_books(self.user_id)
        self.my_books_table.setRowCount(len(my_books))
        for i, b in enumerate(my_books):
            self.my_books_table.setItem(i, 0, QTableWidgetItem(b.get("book_title", "")))
            self.my_books_table.setItem(i, 1, QTableWidgetItem(b.get("book_author", "")))
            self.my_books_table.setItem(i, 2, QTableWidgetItem(b.get("issued_at", "")))
            self.my_books_table.setItem(i, 3, QTableWidgetItem(b.get("deadline", "")))

        all_books = api_client.get_books()
        self.avail_table.setRowCount(len(all_books))
        for i, b in enumerate(all_books):
            self.avail_table.setItem(i, 0, QTableWidgetItem(b.get("title", "")))
            self.avail_table.setItem(i, 1, QTableWidgetItem(b.get("author", "")))
            available = "✅ Доступна" if b.get("quantity_available", 0) > 0 else "❌ Нет в наличии"
            self.avail_table.setItem(i, 2, QTableWidgetItem(available))

    # ==================== 5. ПОСЕЩАЕМОСТЬ ====================
    def create_attendance_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🚪 Моя посещаемость")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        qr_group = QGroupBox("QR-код для входа")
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

        layout.addWidget(qr_group)

        stats = QGroupBox("Статистика")
        stats.setStyleSheet(self._group_style())
        stats_layout = QGridLayout(stats)
        self.present = QLabel("✅ Присутствий: 0")
        self.percent = QLabel("📊 Посещаемость: 0%")
        stats_layout.addWidget(self.present, 0, 0)
        stats_layout.addWidget(self.percent, 0, 1)
        layout.addWidget(stats)

        self.att_table = QTableWidget()
        self.att_table.setColumnCount(3)
        self.att_table.setHorizontalHeaderLabels(["Дата", "Событие", "Примечание"])
        self.att_table.setStyleSheet(self._table_style())
        layout.addWidget(self.att_table)

        return page

    def generate_qr(self):
        try:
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

    # ==================== 6. ДОМАШНИЕ ЗАДАНИЯ ====================
    def create_homework_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🏠 Домашние задания")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Предмет:"))
        self.subject_filter = QComboBox()
        self.subject_filter.addItem("Все", "all")
        self.subject_filter.currentIndexChanged.connect(self.load_homework)
        filter_layout.addWidget(self.subject_filter)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        self.hw_table = QTableWidget()
        self.hw_table.setColumnCount(4)
        self.hw_table.setHorizontalHeaderLabels(["Предмет", "Задание", "Срок сдачи", "Статус"])
        self.hw_table.setStyleSheet(self._table_style())
        layout.addWidget(self.hw_table)

        self.load_homework()
        return page

    def load_homework(self):
        # TODO: Получать через API
        self.hw_table.setRowCount(0)

    # ==================== 7. УВЕДОМЛЕНИЯ ====================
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

    # ==================== 8. НАСТРОЙКИ ====================
    def create_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("⚙️ Настройки")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        notifications_tab = QWidget()
        notifications_layout = QVBoxLayout(notifications_tab)

        notif_group = QGroupBox("Типы уведомлений")
        notif_group.setStyleSheet(self._group_style())
        notif_group_layout = QVBoxLayout(notif_group)

        self.notif_grade = QCheckBox("📝 Уведомления об оценках")
        self.notif_meal = QCheckBox("🍽️ Уведомления о питании")
        self.notif_attendance = QCheckBox("🚪 Уведомления о посещаемости")
        self.notif_library = QCheckBox("📚 Уведомления о библиотеке")
        self.notif_schedule = QCheckBox("📅 Уведомления о расписании")

        self.notif_grade.setChecked(True)
        self.notif_meal.setChecked(True)
        self.notif_attendance.setChecked(True)
        self.notif_library.setChecked(True)
        self.notif_schedule.setChecked(True)

        notif_group_layout.addWidget(self.notif_grade)
        notif_group_layout.addWidget(self.notif_meal)
        notif_group_layout.addWidget(self.notif_attendance)
        notif_group_layout.addWidget(self.notif_library)
        notif_group_layout.addWidget(self.notif_schedule)

        notifications_layout.addWidget(notif_group)
        notifications_layout.addStretch()
        tabs.addTab(notifications_tab, "🔔 Уведомления")

        layout.addWidget(tabs)

        save_btn = QPushButton("💾 Сохранить настройки")
        save_btn.setFixedSize(200, 40)
        save_btn.setStyleSheet("background-color: #28A745; color: white; border-radius: 8px; font-size: 14px;")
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
            }
            QTableWidget::item { padding: 10px; }
            QHeaderView::section {
                background-color: #F8F9FA;
                font-weight: 500;
                padding: 8px;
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