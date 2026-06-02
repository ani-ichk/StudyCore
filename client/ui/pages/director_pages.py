"""Главное окно для директора - работа только через API"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QGroupBox, QComboBox, QFrame, QMessageBox,
    QCheckBox, QTabWidget, QLineEdit, QFormLayout, QSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow


class DirectorMainWindow(BaseMainWindow):
    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="director", available_roles=None, email="", phone=""):
        if available_roles is None:
            available_roles = ["director"]
        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone)
        self.role_changed.connect(self.switch_role)
        self.create_pages()

    def switch_role(self, new_role):
        print(f"DirectorMainWindow: передаем сигнал смены роли на {new_role}")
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
            ("🏠 Главная", 0),
            ("🚪 Пропускная система", 1),
            ("📊 Отчеты", 2),
            ("👥 Сотрудники", 3),
            ("🏫 Школа", 4),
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
            0: self.create_dashboard_page(),
            1: self.create_attendance_page(),
            2: self.create_reports_page(),
            3: self.create_staff_page(),
            4: self.create_school_page(),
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

    # ==================== 0. ГЛАВНАЯ ====================
    def create_dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🏠 Главная")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)

        users = api_client.get_users()
        total_users = len(users)
        students = len([u for u in users if "student" in u.get("roles", [])])
        teachers = len([u for u in users if "teacher" in u.get("roles", [])])
        books = api_client.get_books()

        stats_data = [
            ("👥 Учеников", str(students)),
            ("👩‍🏫 Учителей", str(teachers)),
            ("📚 Книг в библиотеке", str(len(books))),
            ("👤 Всего пользователей", str(total_users)),
        ]

        for label, value in stats_data:
            card = self._create_stat_card(label, value)
            stats_layout.addWidget(card)

        layout.addLayout(stats_layout)
        layout.addStretch()
        return page

    def _create_stat_card(self, label, value):
        card = QFrame()
        card.setFixedHeight(100)
        card.setMinimumWidth(160)
        card.setStyleSheet("background-color: #66001F; border-radius: 16px;")
        card_layout = QVBoxLayout(card)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #FFFFFF;")
        label_label = QLabel(label)
        label_label.setStyleSheet("font-size: 12px; color: #FFFFFF;")
        card_layout.addWidget(value_label)
        card_layout.addWidget(label_label)
        return card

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

    # ==================== 2. ОТЧЕТЫ ====================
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

        self.progress_table = QTableWidget()
        self.progress_table.setColumnCount(4)
        self.progress_table.setHorizontalHeaderLabels(["Класс", "Средний балл", "Успеваемость", "Качество"])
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

        # Вкладка ПИТАНИЕ
        meal_tab = QWidget()
        meal_layout = QVBoxLayout(meal_tab)

        self.meal_table = QTableWidget()
        self.meal_table.setColumnCount(4)
        self.meal_table.setHorizontalHeaderLabels(["Класс", "Обедов продано", "Завтраков продано", "Выручка"])
        self.meal_table.setStyleSheet(self._table_style())
        meal_layout.addWidget(self.meal_table)

        tabs.addTab(meal_tab, "Питание")

        layout.addWidget(tabs)

        export_btn = QPushButton("📎 Экспортировать отчет")
        export_btn.setFixedSize(200, 40)
        export_btn.setStyleSheet(self._button_style_primary())
        export_btn.clicked.connect(lambda: QMessageBox.information(self, "Экспорт", "Функция экспорта в разработке"))
        layout.addWidget(export_btn)

        return page

    # ==================== 3. СОТРУДНИКИ ====================
    def create_staff_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("👥 Сотрудники")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по ФИО или должности...")
        self.search_input.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
        search_layout.addWidget(self.search_input)

        search_btn = QPushButton("🔍 Найти")
        search_btn.setStyleSheet(self._button_style_primary())
        search_btn.clicked.connect(self.search_staff)
        search_layout.addWidget(search_btn)
        layout.addLayout(search_layout)

        self.staff_table = QTableWidget()
        self.staff_table.setColumnCount(5)
        self.staff_table.setHorizontalHeaderLabels(["ID", "ФИО", "Должность", "Email", "Статус"])
        self.staff_table.setStyleSheet(self._table_style())
        self.staff_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.staff_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.staff_table)

        self.load_staff_table()
        return page

    def load_staff_table(self):
        users = api_client.get_users()
        staff = [u for u in users if "teacher" in u.get("roles", []) or "admin" in u.get("roles", [])]

        self.staff_table.setRowCount(len(staff))
        for i, user in enumerate(staff):
            self.staff_table.setItem(i, 0, QTableWidgetItem(str(user.get("id", ""))))
            name = f"{user.get('surname', '')} {user.get('name', '')}"
            self.staff_table.setItem(i, 1, QTableWidgetItem(name))
            roles = ", ".join(user.get("roles", []))
            self.staff_table.setItem(i, 2, QTableWidgetItem(roles))
            self.staff_table.setItem(i, 3, QTableWidgetItem(user.get("email", "-")))
            status = "Активен" if user.get("is_active", True) else "Неактивен"
            status_item = QTableWidgetItem(status)
            status_item.setForeground(QColor("#28A745") if user.get("is_active", True) else QColor("#DC3545"))
            self.staff_table.setItem(i, 4, status_item)

    def search_staff(self):
        search_text = self.search_input.text().strip().lower()
        if not search_text:
            self.load_staff_table()
            return

        users = api_client.get_users()
        staff = [u for u in users if "teacher" in u.get("roles", []) or "admin" in u.get("roles", [])]
        filtered = [s for s in staff if search_text in f"{s.get('surname', '')} {s.get('name', '')}".lower()]

        self.staff_table.setRowCount(len(filtered))
        for i, user in enumerate(filtered):
            self.staff_table.setItem(i, 0, QTableWidgetItem(str(user.get("id", ""))))
            name = f"{user.get('surname', '')} {user.get('name', '')}"
            self.staff_table.setItem(i, 1, QTableWidgetItem(name))
            roles = ", ".join(user.get("roles", []))
            self.staff_table.setItem(i, 2, QTableWidgetItem(roles))
            self.staff_table.setItem(i, 3, QTableWidgetItem(user.get("email", "-")))
            status = "Активен" if user.get("is_active", True) else "Неактивен"
            status_item = QTableWidgetItem(status)
            status_item.setForeground(QColor("#28A745") if user.get("is_active", True) else QColor("#DC3545"))
            self.staff_table.setItem(i, 4, status_item)

    # ==================== 4. ИНФОРМАЦИЯ О ШКОЛЕ ====================
    def create_school_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🏫 Информация о школе")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        info_group = QGroupBox("Основные данные")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)

        self.school_name = QLineEdit("МБОУ СОШ №1")
        self.school_name.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
        info_layout.addRow("Название школы:", self.school_name)

        self.director_name = QLineEdit("Директор")
        self.director_name.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
        info_layout.addRow("Директор:", self.director_name)

        self.school_address = QLineEdit("г. Москва, ул. Школьная, д. 1")
        self.school_address.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
        info_layout.addRow("Адрес:", self.school_address)

        self.school_phone = QLineEdit("+7 (495) 123-45-67")
        self.school_phone.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
        info_layout.addRow("Телефон:", self.school_phone)

        self.school_email = QLineEdit("school1@edu.ru")
        self.school_email.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
        info_layout.addRow("Email:", self.school_email)

        layout.addWidget(info_group)

        stats_group = QGroupBox("Статистика")
        stats_group.setStyleSheet(self._group_style())
        stats_layout = QFormLayout(stats_group)

        users = api_client.get_users()
        students = len([u for u in users if "student" in u.get("roles", [])])
        teachers = len([u for u in users if "teacher" in u.get("roles", [])])
        books = api_client.get_books()

        stats_layout.addRow("Количество учеников:", QLabel(str(students)))
        stats_layout.addRow("Количество учителей:", QLabel(str(teachers)))
        stats_layout.addRow("Количество книг в библиотеке:", QLabel(str(len(books))))

        layout.addWidget(stats_group)

        save_btn = QPushButton("💾 Сохранить изменения")
        save_btn.setStyleSheet(self._button_style_success())
        save_btn.clicked.connect(self.save_school_info)
        layout.addWidget(save_btn)

        return page

    def save_school_info(self):
        QMessageBox.information(self, "Успех", f"Информация о школе сохранена!\n⚠️ ТЕСТОВЫЙ РЕЖИМ: данные не сохранены в БД")

    # ==================== 5. НАСТРОЙКИ ====================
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

        self.notif_reports = QCheckBox("📊 О готовности отчетов")
        self.notif_system = QCheckBox("⚙️ Системные уведомления")
        self.notif_meetings = QCheckBox("📅 О совещаниях")

        self.notif_reports.setChecked(True)
        self.notif_system.setChecked(True)
        self.notif_meetings.setChecked(True)

        notif_group_layout.addWidget(self.notif_reports)
        notif_group_layout.addWidget(self.notif_system)
        notif_group_layout.addWidget(self.notif_meetings)

        notif_layout.addWidget(notif_group)
        notif_layout.addStretch()
        tabs.addTab(notif_tab, "🔔 Уведомления")

        layout.addWidget(tabs)

        save_btn = QPushButton("💾 Сохранить настройки")
        save_btn.setStyleSheet(self._button_style_success())
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        return page

    def save_settings(self):
        QMessageBox.information(self, "Успех", "Настройки сохранены!\n⚠️ ТЕСТОВЫЙ РЕЖИМ: данные не сохранены в БД")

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