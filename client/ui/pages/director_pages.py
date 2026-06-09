"""Главное окно для директора - работа только через API"""

from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QGroupBox, QComboBox, QFrame, QMessageBox,
    QLineEdit, QFormLayout, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QColor

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow
from client.ui.modules import MealWidget, NotificationsWidget, ReportsWidget, SettingsWidget


class DirectorMainWindow(BaseMainWindow):
    """Главное окно директора"""

    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="director",
                 available_roles=None, email="", phone="", patronymic=""):
        if available_roles is None:
            available_roles = ["director"]
        super().__init__(user_id, user_name, user_surname, current_role,
                        available_roles, email, phone, patronymic)
        self.role_changed.connect(self._switch_role)
        self.stat_cards = {}
        self._create_pages()

        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._refresh_dashboard_data)
        self.update_timer.start(30000)

    def _switch_role(self, new_role: str) -> None:
        """Переключение роли"""
        print(f"DirectorMainWindow: смена роли на {new_role}")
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
            ("Главная", 0), ("Пропускная система", 1), ("Питание", 2),
            ("Отчеты и документы", 3), ("Сотрудники", 4), ("Школа", 5),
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
        self.pages = {
            0: self._create_dashboard_page(),
            1: self._create_attendance_page(),
            2: self._create_meal_page(),
            3: self._create_reports_page(),
            4: self._create_staff_page(),
            5: self._create_school_page(),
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

            if index == 0:
                self._refresh_dashboard_data()

    # ==================== 0. ГЛАВНАЯ ====================

    def _create_dashboard_page(self) -> QWidget:
        """Создание главной страницы с дашбордом"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 10, 20, 20)
        layout.setSpacing(20)

        title = QLabel("Главная")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: #1A2C3E; font-family: 'Anonymous Pro';")
        layout.addWidget(title)

        stats_layout = QGridLayout()
        stats_layout.setSpacing(20)
        stats_layout.setColumnStretch(0, 1)
        stats_layout.setColumnStretch(1, 1)
        stats_layout.setColumnStretch(2, 1)
        stats_layout.setColumnStretch(3, 1)

        stat_items = [
            ("Всего пользователей", "total_users", 0, 0),
            ("Книги в библиотеке", "books", 0, 1),
            ("Ключей", "keys", 0, 2),
            ("Сегодня в школе", "today_inside", 0, 3),
            ("Активных", "active", 1, 0),
        ]

        for label, key, row, col in stat_items:
            card = self._create_stat_card(label, "Загрузка...")
            stats_layout.addWidget(card, row, col)
            self.stat_cards[key] = card

        layout.addLayout(stats_layout)

        notifications_title = QLabel("Последние уведомления")
        notifications_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 10px; font-family: 'Anonymous Pro';")
        layout.addWidget(notifications_title)

        self.notifications_preview_table = QTableWidget()
        self.notifications_preview_table.setColumnCount(3)
        self.notifications_preview_table.setHorizontalHeaderLabels(["Дата", "Тип", "Сообщение"])
        self._setup_fixed_table(self.notifications_preview_table, [140, 120, 400], 250)
        layout.addWidget(self.notifications_preview_table)

        refresh_btn = QPushButton("Обновить данные")
        refresh_btn.setStyleSheet(self._button_style("primary"))
        refresh_btn.setFixedSize(180, 40)
        refresh_btn.clicked.connect(self._refresh_dashboard_data)
        layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addStretch()
        self._refresh_dashboard_data()
        return page

    def _create_stat_card(self, label: str, value: str) -> QFrame:
        """Создание карточки статистики"""
        card = QFrame()
        card.setFixedHeight(110)
        card.setMinimumWidth(180)
        card.setStyleSheet("background-color: #66001F; border-radius: 16px;")

        card_layout = QVBoxLayout(card)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.setSpacing(5)

        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #FFFFFF;")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label_label = QLabel(label)
        label_label.setStyleSheet("font-size: 13px; color: #FFFFFF;")
        label_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card_layout.addWidget(value_label)
        card_layout.addWidget(label_label)

        card.value_label = value_label
        return card

    def _refresh_dashboard_data(self) -> None:
        """Обновление данных на главной странице"""
        try:
            users = api_client.get_users()
            total_users = len(users)
            active_users = len([u for u in users if u.get("is_active", True)])
            books = api_client.get_books()
            keys = api_client.get_keys()

            if "total_users" in self.stat_cards:
                self.stat_cards["total_users"].value_label.setText(str(total_users))
            if "active" in self.stat_cards:
                self.stat_cards["active"].value_label.setText(str(active_users))
            if "books" in self.stat_cards:
                self.stat_cards["books"].value_label.setText(str(len(books)))
            if "keys" in self.stat_cards:
                self.stat_cards["keys"].value_label.setText(str(len(keys)))

            try:
                stats = api_client.get_today_attendance_stats()
                currently_inside = stats.get('currently_inside', 0) if stats else 0
            except:
                currently_inside = 0

            if "today_inside" in self.stat_cards:
                self.stat_cards["today_inside"].value_label.setText(str(currently_inside))

            self._load_recent_notifications()
        except Exception as e:
            print(f"Refresh dashboard error: {e}")

    def _load_recent_notifications(self) -> None:
        """Загрузка последних уведомлений"""
        try:
            notifications = api_client.get_notifications()
            recent = notifications[:10]

            self.notifications_preview_table.setRowCount(len(recent))
            for i, notif in enumerate(recent):
                date_str = notif.get("created_at", "")
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    pass
                self.notifications_preview_table.setItem(i, 0, QTableWidgetItem(date_str))

                notif_type = notif.get("type", "")
                type_display = {
                    "ATTENDANCE": "Посещаемость", "GRADE": "Оценка", "LIBRARY": "Библиотека",
                    "SCHEDULE": "Расписание", "MEAL": "Питание", "GENERAL": "Общее"
                }.get(notif_type, notif_type)
                self.notifications_preview_table.setItem(i, 1, QTableWidgetItem(type_display))
                self.notifications_preview_table.setItem(i, 2, QTableWidgetItem(notif.get("message", "")))
        except Exception as e:
            print(f"Load recent notifications error: {e}")

    # ==================== 1. ПРОПУСКНАЯ СИСТЕМА ====================

    def _create_attendance_page(self) -> QWidget:
        """Страница пропускной системы"""
        from client.ui.modules import AttendanceWidget

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)

        attendance_widget = AttendanceWidget(self.user_id, self)
        layout.addWidget(attendance_widget)
        return page

    # ==================== 2. ПИТАНИЕ ====================

    def _create_meal_page(self) -> QWidget:
        """Страница питания"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)

        self.meal_widget = MealWidget(self.user_id, self)
        layout.addWidget(self.meal_widget)
        return page

    # ==================== 3. ОТЧЕТЫ И ДОКУМЕНТЫ ====================

    def _create_reports_page(self) -> QWidget:
        """Страница отчетов"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)

        reports_widget = ReportsWidget(self.user_id, self)
        layout.addWidget(reports_widget)
        return page

    # ==================== 4. СОТРУДНИКИ ====================

    def _create_staff_page(self) -> QWidget:
        """Страница сотрудников с компактным расположением"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 10, 20, 20)  # Уменьшаем отступы
        layout.setSpacing(10)  # Уменьшаем расстояние между элементами

        # Заголовок - компактный
        title = QLabel("Сотрудники")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1A2C3E; font-family: 'Anonymous Pro';")
        title.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(title)

        # Панель поиска - компактная
        search_layout = QHBoxLayout()
        search_layout.setSpacing(8)
        search_layout.setContentsMargins(0, 0, 0, 0)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по ФИО или должности...")
        self.search_input.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 6px; padding: 6px 10px;")
        self.search_input.textChanged.connect(self._search_staff)
        search_layout.addWidget(self.search_input)

        search_btn = QPushButton("Найти")
        search_btn.setFixedSize(80, 32)
        search_btn.setStyleSheet(self._button_style("primary"))
        search_btn.clicked.connect(self._search_staff)
        search_layout.addWidget(search_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(80, 32)
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_staff_table)
        search_layout.addWidget(refresh_btn)

        search_layout.addStretch()
        layout.addLayout(search_layout)

        # Таблица - без лишних отступов
        self.staff_table = QTableWidget()
        self.staff_table.setColumnCount(6)
        self.staff_table.setHorizontalHeaderLabels(["ID", "ФИО", "Должность", "Предметы", "Email", "Статус"])
        self.staff_table.setStyleSheet(self._table_style())
        self.staff_table.setMinimumHeight(400)

        # Настройка ширины колонок
        self.staff_table.setColumnWidth(0, 50)
        self.staff_table.setColumnWidth(1, 150)
        self.staff_table.setColumnWidth(2, 120)
        self.staff_table.setColumnWidth(3, 150)
        self.staff_table.setColumnWidth(4, 180)
        self.staff_table.setColumnWidth(5, 80)

        self.staff_table.horizontalHeader().setStretchLastSection(True)
        self.staff_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.staff_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.staff_table.setAlternatingRowColors(True)

        layout.addWidget(self.staff_table)

        self._load_staff_table()
        return page

    def _load_staff_table(self) -> None:
        """Загрузка таблицы сотрудников"""
        try:
            users = api_client.get_users()
            role_display = {
                "admin": "Администратор", "teacher": "Учитель", "student": "Ученик",
                "parent": "Родитель", "deputy": "Завуч", "security": "Охранник",
                "cashier": "Кассир", "librarian": "Библиотекарь", "director": "Директор", "staff": "Персонал"
            }

            staff = [u for u in users if any(role in u.get("roles", []) for role in
                     ["teacher", "admin", "staff", "deputy", "security", "cashier", "librarian", "director"])]

            self.staff_table.setRowCount(len(staff))
            for i, user in enumerate(staff):
                user_id = user.get("id", "")
                self.staff_table.setItem(i, 0, QTableWidgetItem(str(user_id)))
                self.staff_table.setItem(i, 1, QTableWidgetItem(f"{user.get('surname', '')} {user.get('name', '')}"))

                roles = user.get("roles", [])
                role_str = ", ".join([role_display.get(r, r) for r in roles])
                self.staff_table.setItem(i, 2, QTableWidgetItem(role_str))

                subjects_str = "-"
                if "teacher" in roles:
                    try:
                        teacher_info = api_client.get_teacher_info(user_id)
                        if teacher_info:
                            subjects = teacher_info.get("subjects", [])
                            subjects_str = ", ".join(subjects) if subjects else "-"
                    except:
                        pass
                self.staff_table.setItem(i, 3, QTableWidgetItem(subjects_str))

                email = user.get("email", "-")
                self.staff_table.setItem(i, 4, QTableWidgetItem(email if email else "-"))

                is_active = user.get("is_active", True)
                status = "Активен" if is_active else "Неактивен"
                status_item = QTableWidgetItem(status)
                status_item.setForeground(QColor("#28A745") if is_active else QColor("#DC3545"))
                self.staff_table.setItem(i, 5, status_item)
        except Exception as e:
            print(f"Load staff table error: {e}")

    def _search_staff(self) -> None:
        """Поиск сотрудников"""
        search_text = self.search_input.text().strip().lower()
        if not search_text:
            self._load_staff_table()
            return

        users = api_client.get_users()
        role_display = {
            "admin": "Администратор", "teacher": "Учитель", "student": "Ученик",
            "parent": "Родитель", "deputy": "Завуч", "security": "Охранник",
            "cashier": "Кассир", "librarian": "Библиотекарь", "director": "Директор", "staff": "Персонал"
        }

        staff = [u for u in users if any(role in u.get("roles", []) for role in
                 ["teacher", "admin", "staff", "deputy", "security", "cashier", "librarian", "director"])]

        filtered = []
        for user in staff:
            full_name = f"{user.get('surname', '')} {user.get('name', '')}".lower()
            roles_str = " ".join(user.get("roles", [])).lower()
            if search_text in full_name or search_text in roles_str:
                filtered.append(user)

        self.staff_table.setRowCount(len(filtered))
        for i, user in enumerate(filtered):
            user_id = user.get("id", "")
            self.staff_table.setItem(i, 0, QTableWidgetItem(str(user_id)))
            self.staff_table.setItem(i, 1, QTableWidgetItem(f"{user.get('surname', '')} {user.get('name', '')}"))

            roles = user.get("roles", [])
            role_str = ", ".join([role_display.get(r, r) for r in roles])
            self.staff_table.setItem(i, 2, QTableWidgetItem(role_str))

            subjects_str = "-"
            if "teacher" in roles:
                try:
                    teacher_info = api_client.get_teacher_info(user_id)
                    if teacher_info:
                        subjects = teacher_info.get("subjects", [])
                        subjects_str = ", ".join(subjects) if subjects else "-"
                except:
                    pass
            self.staff_table.setItem(i, 3, QTableWidgetItem(subjects_str))

            email = user.get("email", "-")
            self.staff_table.setItem(i, 4, QTableWidgetItem(email if email else "-"))

            is_active = user.get("is_active", True)
            status = "Активен" if is_active else "Неактивен"
            status_item = QTableWidgetItem(status)
            status_item.setForeground(QColor("#28A745") if is_active else QColor("#DC3545"))
            self.staff_table.setItem(i, 5, status_item)

    # ==================== 5. ИНФОРМАЦИЯ О ШКОЛЕ ====================

    def _create_school_page(self) -> QWidget:
        """Страница информации о школе"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        title = QLabel("Информация о школе")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E; font-family: 'Anonymous Pro';")
        layout.addWidget(title)

        info_group = QGroupBox("Основные данные")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)
        info_layout.setSpacing(15)

        field_style = "border: 1px solid #D1D1D6; border-radius: 8px; padding: 10px; font-size: 14px;"
        label_style = "font-size: 16px; font-weight: bold; color: #1A2C3E;"

        self.school_name = QLineEdit("МБОУ СОШ №1")
        self.school_name.setStyleSheet(field_style)
        info_layout.addRow(QLabel("Название школы:"), self.school_name)
        info_layout.labelForField(self.school_name).setStyleSheet(label_style)

        self.director_name = QLineEdit(f"{self.user_surname} {self.user_name}")
        self.director_name.setStyleSheet(field_style)
        info_layout.addRow(QLabel("Директор:"), self.director_name)
        info_layout.labelForField(self.director_name).setStyleSheet(label_style)

        self.school_address = QLineEdit("г. Москва, ул. Школьная, д. 1")
        self.school_address.setStyleSheet(field_style)
        info_layout.addRow(QLabel("Адрес:"), self.school_address)
        info_layout.labelForField(self.school_address).setStyleSheet(label_style)

        self.school_phone = QLineEdit("+7 (495) 123-45-67")
        self.school_phone.setStyleSheet(field_style)
        info_layout.addRow(QLabel("Телефон:"), self.school_phone)
        info_layout.labelForField(self.school_phone).setStyleSheet(label_style)

        self.school_email = QLineEdit("school1@edu.ru")
        self.school_email.setStyleSheet(field_style)
        info_layout.addRow(QLabel("Email:"), self.school_email)
        info_layout.labelForField(self.school_email).setStyleSheet(label_style)

        layout.addWidget(info_group)

        stats_group = QGroupBox("Статистика")
        stats_group.setStyleSheet(self._group_style())
        stats_layout = QFormLayout(stats_group)
        stats_layout.setSpacing(15)

        users = api_client.get_users()
        students = len([u for u in users if "student" in u.get("roles", [])])
        teachers = len([u for u in users if "teacher" in u.get("roles", [])])
        books = api_client.get_books()

        stats_layout.addRow(QLabel("Количество учеников:"), QLabel(str(students)))
        stats_layout.addRow(QLabel("Количество учителей:"), QLabel(str(teachers)))
        stats_layout.addRow(QLabel("Количество книг в библиотеке:"), QLabel(str(len(books))))

        for i in range(stats_layout.rowCount()):
            item = stats_layout.itemAt(i, QFormLayout.ItemRole.LabelRole)
            if item and item.widget():
                item.widget().setStyleSheet("font-size: 16px; font-weight: bold; color: #1A2C3E;")
            item = stats_layout.itemAt(i, QFormLayout.ItemRole.FieldRole)
            if item and item.widget():
                item.widget().setStyleSheet("font-size: 16px; color: #114F99; font-weight: bold;")

        layout.addWidget(stats_group)

        save_btn = QPushButton("Сохранить изменения")
        save_btn.setStyleSheet(self._button_style("success"))
        save_btn.setFixedSize(200, 45)
        save_btn.clicked.connect(self._save_school_info)
        layout.addWidget(save_btn)

        return page

    def _save_school_info(self) -> None:
        """Сохранение информации о школе"""
        QMessageBox.information(self, "Успех", "Информация о школе сохранена!")

    # ==================== 6. УВЕДОМЛЕНИЯ ====================

    def _create_notifications_page(self) -> QWidget:
        """Страница уведомлений"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)

        notifications_widget = NotificationsWidget(self.user_id, self)
        layout.addWidget(notifications_widget)
        return page

    # ==================== 7. НАСТРОЙКИ ====================

    def _create_settings_page(self) -> QWidget:
        """Страница настроек"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)

        settings_widget = SettingsWidget(self)
        layout.addWidget(settings_widget)
        return page

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

    def _setup_fixed_table(self, table: QTableWidget, column_widths: list, fixed_height: int) -> None:
        """Настройка таблицы с фиксированными размерами"""
        table.setFixedHeight(fixed_height)
        table.setMinimumHeight(fixed_height)
        table.setMaximumHeight(fixed_height)

        for col, width in enumerate(column_widths):
            if col < table.columnCount():
                table.setColumnWidth(col, width)

        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setAlternatingRowColors(True)
        table.setShowGrid(True)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(32)
        table.horizontalHeader().setStretchLastSection(False)
        table.horizontalHeader().setMinimumHeight(32)

        if column_widths:
            table.horizontalHeader().setSectionResizeMode(len(column_widths) - 1, QHeaderView.ResizeMode.Stretch)

    def _table_style(self) -> str:
        """Стиль таблиц"""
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
        """Стиль групп"""
        return """
            QGroupBox {
                font-family: 'Anonymous Pro';
                font-size: 18px;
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