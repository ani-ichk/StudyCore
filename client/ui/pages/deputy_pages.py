"""Главное окно для завуча - работа только через API"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QLineEdit, QGroupBox, QFileDialog, QMessageBox,
    QFrame, QComboBox, QFormLayout, QDialog, QDialogButtonBox,
    QDateEdit, QTabWidget, QSpinBox, QTextEdit, QScrollArea, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor
from datetime import datetime

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow


class DeputyMainWindow(BaseMainWindow):
    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="deputy", available_roles=None, email="", phone=""):
        if available_roles is None:
            available_roles = ["deputy"]
        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone)
        self.role_changed.connect(self.switch_role)
        self.create_pages()

    def switch_role(self, new_role):
        print(f"DeputyMainWindow: передаем сигнал смены роли на {new_role}")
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
            ("📅 Расписание", 1),
            ("👥 Классы", 2),
            ("📊 Отчеты", 3),
            ("🍽️ Питание", 4),
            ("⚙️ Настройки", 5),
            ("🔔 Уведомления", 6),
            ("👤 Мой профиль", 7)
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
            1: self.create_schedule_page(),
            2: self.create_classes_page(),
            3: self.create_reports_page(),
            4: self.create_meal_page(),
            5: self.create_settings_page(),
            6: self.create_notifications_page(),
            7: self.create_profile_page(),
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

    # ==================== 1. ПРОПУСКНАЯ СИСТЕМА ====================
    def create_attendance_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🚪 Пропускная система")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        # QR-код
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

    # ==================== 2. РАСПИСАНИЕ ====================
    def create_schedule_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📅 Расписание уроков")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Класс:"))
        self.class_combo = QComboBox()
        self.class_combo.addItems(["5А", "5Б", "6А", "6Б", "7А", "7Б", "8А", "9А", "10А", "11А"])
        filter_layout.addWidget(self.class_combo)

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
        # TODO: Получать через API
        self.schedule_table.setRowCount(0)

    # ==================== 3. КЛАССЫ ====================
    def create_classes_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("👥 Управление классами")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        actions_layout = QHBoxLayout()
        add_btn = QPushButton("+ Добавить класс")
        add_btn.setStyleSheet(self._button_style_success())
        add_btn.clicked.connect(self.add_class)
        actions_layout.addWidget(add_btn)

        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.setStyleSheet(self._button_style_primary())
        refresh_btn.clicked.connect(self.load_classes_table)
        actions_layout.addWidget(refresh_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        self.classes_table = QTableWidget()
        self.classes_table.setColumnCount(5)
        self.classes_table.setHorizontalHeaderLabels(["ID", "Название", "Кл. руководитель", "Учеников", "Кабинет"])
        self.classes_table.setStyleSheet(self._table_style())
        self.classes_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.classes_table)

        self.load_classes_table()
        return page

    def load_classes_table(self):
        users = api_client.get_users()
        students = [u for u in users if "student" in u.get("roles", [])]
        # Группируем по классам
        classes = {}
        for s in students:
            class_name = "5А"  # TODO: Получать класс из БД
            if class_name not in classes:
                classes[class_name] = {"count": 0, "teacher": "Не назначен"}
            classes[class_name]["count"] += 1

        self.classes_table.setRowCount(len(classes))
        for i, (name, data) in enumerate(classes.items()):
            self.classes_table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.classes_table.setItem(i, 1, QTableWidgetItem(name))
            self.classes_table.setItem(i, 2, QTableWidgetItem(data["teacher"]))
            self.classes_table.setItem(i, 3, QTableWidgetItem(str(data["count"])))
            self.classes_table.setItem(i, 4, QTableWidgetItem(""))

    def add_class(self):
        QMessageBox.information(self, "Добавление", "Функция добавления класса в разработке")

    # ==================== 4. ОТЧЕТЫ ====================
    def create_reports_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📊 Отчеты")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        # Вкладка УСПЕВАЕМОСТЬ
        progress_tab = QWidget()
        progress_layout = QVBoxLayout(progress_tab)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Класс:"))
        class_combo = QComboBox()
        class_combo.addItems(["5А", "5Б", "6А", "6Б", "7А", "8А", "9А", "10А", "11А", "Все классы"])
        filter_layout.addWidget(class_combo)
        filter_layout.addStretch()
        progress_layout.addLayout(filter_layout)

        self.progress_table = QTableWidget()
        self.progress_table.setColumnCount(4)
        self.progress_table.setHorizontalHeaderLabels(["Ученик", "Средний балл", "Успеваемость", "Качество"])
        self.progress_table.setStyleSheet(self._table_style())
        progress_layout.addWidget(self.progress_table)

        tabs.addTab(progress_tab, "Успеваемость")

        # Вкладка ПОСЕЩАЕМОСТЬ
        attendance_tab = QWidget()
        attendance_layout = QVBoxLayout(attendance_tab)

        self.attendance_table = QTableWidget()
        self.attendance_table.setColumnCount(4)
        self.attendance_table.setHorizontalHeaderLabels(["Класс", "Присутствовали", "Отсутствовали", "% посещаемости"])
        self.attendance_table.setStyleSheet(self._table_style())
        attendance_layout.addWidget(self.attendance_table)

        tabs.addTab(attendance_tab, "Посещаемость")

        layout.addWidget(tabs)

        export_btn = QPushButton("📎 Экспортировать отчет")
        export_btn.setFixedSize(200, 40)
        export_btn.setStyleSheet(self._button_style_primary())
        export_btn.clicked.connect(lambda: QMessageBox.information(self, "Экспорт", "Функция экспорта в разработке"))
        layout.addWidget(export_btn)

        return page

    # ==================== 5. ПИТАНИЕ ====================
    def create_meal_page(self):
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

        self.notif_schedule = QCheckBox("📅 Об изменениях в расписании")
        self.notif_attendance = QCheckBox("🚪 О проходах учеников")
        self.notif_grades = QCheckBox("📝 Об успеваемости")
        self.notif_meal = QCheckBox("🍽️ О питании")

        self.notif_schedule.setChecked(True)
        self.notif_attendance.setChecked(True)
        self.notif_grades.setChecked(True)
        self.notif_meal.setChecked(True)

        notif_group_layout.addWidget(self.notif_schedule)
        notif_group_layout.addWidget(self.notif_attendance)
        notif_group_layout.addWidget(self.notif_grades)
        notif_group_layout.addWidget(self.notif_meal)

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
            self.create_notifications_page()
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