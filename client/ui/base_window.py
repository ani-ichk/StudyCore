"""Базовый класс для всех окон с единым дизайном"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QPushButton, QLabel, QFrame, QMessageBox, QComboBox, QFileDialog,
    QGroupBox, QFormLayout, QLineEdit, QDialog, QDialogButtonBox,
    QTableWidget, QHeaderView, QSizePolicy, QScrollArea
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QPainter, QPainterPath, QIcon
from datetime import datetime
from pathlib import Path

from client.api_client import api_client


# Конфигурация меню для каждой роли
# Конфигурация меню для каждой роли
ROLE_MENU_CONFIG = {
    "admin": {
        "name": "Администратор",
        "icon": "👑",
        "menu_items": [
            ("Главная", 0), ("Пользователи", 1), ("Пропускная система", 2),
            ("Ключница", 3), ("Кошелек", 4), ("Отчеты и документы", 5),
            ("Уведомления", 6), ("Настройки", 7), ("Мой профиль", 8)
        ]
    },
    "teacher": {
        "name": "Учитель", "icon": "👩‍🏫",
        "menu_items": [
            ("Пропускная система", 0), ("Электронный дневник", 1), ("Питание", 2),
            ("Расписание", 3), ("Мой класс", 4), ("Отчеты", 5),
            ("Настройки", 6), ("Мой профиль", 7)
        ]
    },
    "student": {
        "name": "Ученик", "icon": "🧑‍🎓",
        "menu_items": [
            ("Мой дневник", 0), ("Расписание", 1), ("Питание", 2),
            ("Библиотека", 3), ("Посещаемость", 4), ("Домашние задания", 5),
            ("Настройки", 6), ("Уведомления", 7), ("Мой профиль", 8)
        ]
    },
    "parent": {
        "name": "Родитель", "icon": "👪",
        "menu_items": [
            ("Дневник", 0), ("Расписание", 1), ("Питание", 2),
            ("Библиотека", 3), ("Посещаемость", 4), ("Успеваемость", 5),
            ("Домашние задания", 6), ("Настройки", 7), ("Уведомления", 8), ("Мой профиль", 9)
        ]
    },
    "deputy": {
        "name": "Завуч", "icon": "📋",
        "menu_items": [
            ("Пропускная система", 0), ("Расписание", 1), ("Классы", 2),
            ("Отчеты и документы", 3), ("Питание", 4), ("Настройки", 5),
            ("Уведомления", 6), ("Мой профиль", 7)
        ]
    },
    "security": {
        "name": "Охранник", "icon": "🛡️",
        "menu_items": [
            ("Пропускная система", 0),
            ("Ключница", 1),
            ("Питание", 2),
            ("Уведомления", 3),
            ("Настройки", 4),
            ("Мой профиль", 5)
        ]
    },
    "cashier": {
        "name": "Кассир", "icon": "💳",
        "menu_items": [
            ("Терминал оплаты", 0),
            ("Пропускная система", 1),
            ("История операций", 2),
            ("Управление меню", 3),
            ("Документы и отчеты", 4),
            ("Уведомления", 5),
            ("Настройки", 6),
            ("Мой профиль", 7)
        ]
    },
    "librarian": {
        "name": "Библиотекарь", "icon": "📚",
        "menu_items": [
            ("Пропускная система", 0),
            ("Выдача/возврат", 1),
            ("Каталог книг", 2),
            ("Должники", 3),
            ("Питание", 4),
            ("Уведомления", 5),
            ("Настройки", 6),
            ("Мой профиль", 7)
        ]
    },
    "director": {
        "name": "Директор", "icon": "🎓",
        "menu_items": [
            ("Главная", 0), ("Пропускная система", 1), ("Питание", 2),
            ("Отчеты и документы", 3), ("Сотрудники", 4), ("Школа", 5),
            ("Уведомления", 6), ("Настройки", 7), ("Мой профиль", 8)
        ]
    }
}

class EditProfileDialog(QDialog):
    """Диалог редактирования профиля пользователя"""

    def __init__(self, user_data: dict, parent=None):
        super().__init__(parent)
        self.user_data = user_data.copy()
        self.setWindowTitle("Редактирование профиля")
        self.setMinimumWidth(450)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        # Поля формы
        self.surname_edit = QLineEdit()
        self.surname_edit.setText(self.user_data.get("surname", ""))
        self.surname_edit.setPlaceholderText("Фамилия")
        form_layout.addRow("Фамилия:", self.surname_edit)

        self.name_edit = QLineEdit()
        self.name_edit.setText(self.user_data.get("name", ""))
        self.name_edit.setPlaceholderText("Имя")
        form_layout.addRow("Имя:", self.name_edit)

        self.patronymic_edit = QLineEdit()
        self.patronymic_edit.setText(self.user_data.get("patronymic", ""))
        self.patronymic_edit.setPlaceholderText("Отчество (необязательно)")
        form_layout.addRow("Отчество:", self.patronymic_edit)

        self.email_edit = QLineEdit()
        self.email_edit.setText(self.user_data.get("email", ""))
        self.email_edit.setPlaceholderText("example@mail.ru")
        form_layout.addRow("Email:", self.email_edit)

        self.phone_edit = QLineEdit()
        self.phone_edit.setText(self.user_data.get("phone", ""))
        self.phone_edit.setPlaceholderText("+7 (XXX) XXX-XX-XX")
        form_layout.addRow("Телефон:", self.phone_edit)

        layout.addWidget(form_widget)

        # Кнопки
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_accept(self) -> None:
        """Валидация данных перед сохранением"""
        if not self.surname_edit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Фамилия не может быть пустой!")
            return
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Имя не может быть пустым!")
            return

        email = self.email_edit.text().strip()
        if email:
            import re
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                QMessageBox.warning(self, "Ошибка", "Неверный формат email!")
                return
        self.accept()

    def get_data(self) -> dict:
        """Получение данных из формы"""
        return {
            "surname": self.surname_edit.text().strip(),
            "name": self.name_edit.text().strip(),
            "patronymic": self.patronymic_edit.text().strip() or None,
            "email": self.email_edit.text().strip() or None,
            "phone": self.phone_edit.text().strip() or None,
        }


class BaseMainWindow(QMainWindow):
    """Базовый класс для всех окон с единой структурой и дизайном"""

    logout_signal = pyqtSignal()
    role_changed = pyqtSignal(str)

    def __init__(self, user_id: int, user_name: str, user_surname: str,
                 current_role: str, available_roles: list,
                 email: str = "", phone: str = "", patronymic: str = ""):
        """
        Инициализация базового окна

        Args:
            user_id: ID пользователя
            user_name: Имя пользователя
            user_surname: Фамилия пользователя
            current_role: Текущая роль
            available_roles: Список доступных ролей
            email: Email пользователя
            phone: Телефон пользователя
            patronymic: Отчество пользователя
        """
        super().__init__()
        self.user_id = user_id
        self.user_name = user_name
        self.user_surname = user_surname
        self.user_patronymic = patronymic
        self.user_email = email
        self.user_phone = phone
        self.current_role = current_role
        self.available_roles = available_roles
        self.role_config = ROLE_MENU_CONFIG.get(current_role, ROLE_MENU_CONFIG["student"])
        self.pages = {}
        self.menu_buttons = {}
        self.selected_documents = {}

        self.setWindowTitle(f"STUDY CORE - {self.role_config['name']}")
        self.setMinimumSize(1024, 700)
        self.resize(1280, 800)
        self._set_app_icon()
        self._setup_base_ui()

    def _set_app_icon(self) -> None:
        """Установка иконки приложения"""
        icon_paths = [
            Path("client/ui/resources/logo.ico"),
            Path("server/img/logo.ico"),
            Path("logo.ico"),
        ]

        for icon_path in icon_paths:
            if icon_path.exists():
                self.setWindowIcon(QIcon(str(icon_path)))
                return

    def _setup_base_ui(self) -> None:
        """Настройка базовой структуры интерфейса"""
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        central_widget.setStyleSheet("#centralWidget { background-color: #F5F7FA; }")
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Верхнее меню
        top_menu = self._create_top_menu()
        main_layout.addWidget(top_menu)

        # Контент (боковое меню + основная область)
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Боковое меню - сохраняем ссылку для адаптивности
        self.side_menu = self._create_side_menu()
        self.side_menu.setFixedWidth(250)
        content_layout.addWidget(self.side_menu)

        # Основная область с прокруткой
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("QStackedWidget { background-color: #F5F7FA; border: none; }")

        self.scroll_area.setWidget(self.content_stack)
        content_layout.addWidget(self.scroll_area, stretch=1)

        main_layout.addLayout(content_layout)

    def _create_top_menu(self) -> QFrame:
        """Создание верхней панели с логотипом и управлением"""
        top_menu = QFrame()
        top_menu.setFixedHeight(60)
        top_menu.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #EDF1F4, stop:1 #CAD3DC);
                border: none;
            }
        """)

        top_layout = QHBoxLayout(top_menu)
        top_layout.setContentsMargins(20, 0, 20, 0)

        # Логотип
        logo_label = QLabel("STUDY CORE")
        logo_label.setStyleSheet("font-family: 'Anonymous Pro'; font-size: 24px; font-weight: bold; color: #0B2249; letter-spacing: 2px;")
        top_layout.addWidget(logo_label)

        top_layout.addStretch()

        # Приветствие
        welcome_label = QLabel(f"Добро пожаловать, {self.user_surname} {self.user_name}")
        welcome_label.setStyleSheet("font-family: 'Anonymous Pro'; font-size: 16px; color: #114F99; font-weight: 500;")
        top_layout.addWidget(welcome_label)

        top_layout.addStretch()

        # Селектор ролей (если их несколько)
        if len(self.available_roles) > 1:
            role_frame = QFrame()
            role_frame.setFixedSize(120, 40)
            role_frame.setStyleSheet("QFrame { background: rgba(208, 208, 208, 0.29); border: 1px solid #3498DB; border-radius: 20px; }")
            role_layout = QHBoxLayout(role_frame)
            role_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            role_layout.setContentsMargins(0, 0, 0, 0)

            self.role_selector = QComboBox()
            self.role_selector.setStyleSheet("""
                QComboBox { background: transparent; border: none; font-family: 'Anonymous Pro'; font-size: 12px; color: #3498DB; padding: 8px; }
                QComboBox::drop-down { border: none; }
                QComboBox QAbstractItemView { background-color: white; border: 1px solid #3498DB; border-radius: 8px; selection-background-color: #114F99; selection-color: white; }
            """)

            role_names = {
                "admin": "Администратор", "teacher": "Учитель", "student": "Ученик",
                "parent": "Родитель", "deputy": "Завуч", "security": "Охранник",
                "cashier": "Кассир", "librarian": "Библиотекарь", "director": "Директор", "staff": "Персонал"
            }

            for role in self.available_roles:
                self.role_selector.addItem(role_names.get(role, role), role)

            current_index = self.role_selector.findData(self.current_role)
            if current_index >= 0:
                self.role_selector.setCurrentIndex(current_index)

            self.role_selector.currentIndexChanged.connect(self._on_role_changed)
            role_layout.addWidget(self.role_selector)
            top_layout.addWidget(role_frame)
        else:
            # Бейдж с текущей ролью
            role_badge = QLabel(f"{self.role_config['icon']} {self.role_config['name']}")
            role_badge.setFixedSize(160, 40)
            role_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            role_badge.setStyleSheet("QLabel { background: rgba(208, 208, 208, 0.29); border: 1px solid #3498DB; border-radius: 20px; font-family: 'Anonymous Pro'; font-size: 12px; color: #3498DB; }")
            top_layout.addWidget(role_badge)

        # Кнопка выхода
        logout_btn = QPushButton("Выход")
        logout_btn.setFixedSize(80, 40)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setStyleSheet("QPushButton { background: rgba(208, 208, 208, 0.29); border: 1px solid #66001F; border-radius: 20px; font-family: 'Anonymous Pro'; font-size: 12px; color: #66001F; } QPushButton:hover { background: rgba(208, 208, 208, 0.5); }")
        logout_btn.clicked.connect(self._on_logout)
        top_layout.addWidget(logout_btn)

        return top_menu

    def _on_role_changed(self, index: int) -> None:
        """Обработчик смены роли"""
        if hasattr(self, 'role_selector'):
            new_role = self.role_selector.itemData(index)
            if new_role and new_role != self.current_role:
                self.role_changed.emit(new_role)

    def _create_side_menu(self) -> QFrame:
        """Создание бокового меню с центрированными кнопками"""
        side_menu = QFrame()
        side_menu.setObjectName("sideMenu")
        side_menu.setStyleSheet("""
            QFrame#sideMenu {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #114F99, stop:1 #0B2249);
                border: none;
            }
        """)

        # Основной вертикальный layout для side_menu
        main_layout = QVBoxLayout(side_menu)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Добавляем растяжку сверху
        main_layout.addStretch()

        # Контейнер для кнопок
        buttons_container = QWidget()
        buttons_container.setStyleSheet("background: transparent;")
        buttons_layout = QVBoxLayout(buttons_container)
        buttons_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        buttons_layout.setSpacing(12)
        buttons_layout.setContentsMargins(10, 0, 10, 0)

        for text, index in self.role_config["menu_items"]:
            btn = QPushButton(text)
            btn.setFixedSize(220, 48)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background: rgba(208, 208, 208, 0.21);
                    border: 1px solid #8D8080;
                    border-radius: 24px;
                    font-family: 'Anonymous Pro';
                    font-size: 14px;
                    font-weight: 500;
                    color: #FFFFFF;
                    text-align: center;
                }
                QPushButton:hover {
                    background: rgba(208, 208, 208, 0.35);
                    border: 1px solid #FFFFFF;
                }
            """)
            btn.clicked.connect(lambda checked, idx=index: self.switch_page(idx))
            buttons_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)
            self.menu_buttons[index] = btn

        buttons_layout.addStretch()

        # Добавляем контейнер в side_menu
        main_layout.addWidget(buttons_container, alignment=Qt.AlignmentFlag.AlignCenter)

        # Добавляем растяжку снизу
        main_layout.addStretch()

        return side_menu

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
                self._load_homework()
            elif index == 6:  # Настройки - не нужно обновлять
                pass
            elif index == 7 and self.notifications_widget:  # Уведомления
                self.notifications_widget.load_notifications()

    # ==================== Методы стилей ====================

    def _group_style(self) -> str:
        """Стиль для группы элементов"""
        return """
            QGroupBox {
                font-family: 'Anonymous Pro';
                font-size: 15px;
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
        """Стиль для таблиц"""
        return """
            QTableWidget {
                background-color: white;
                border: 1px solid #E5E9F0;
                border-radius: 10px;
                gridline-color: #E5E9F0;
                font-family: 'Anonymous Pro';
                font-size: 12px;
                alternate-background-color: #F8F9FA;
            }
            QTableWidget::item { padding: 8px; }
            QHeaderView::section {
                background-color: #F8F9FA;
                font-weight: 600;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #E5E9F0;
            }
            QTableWidget::indicator { width: 18px; height: 18px; }
        """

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
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setStretchLastSection(False)

        if len(column_widths) > 0:
            table.horizontalHeader().setSectionResizeMode(len(column_widths) - 1, QHeaderView.ResizeMode.Stretch)

    def _button_style(self, level: str = "primary") -> str:
        """Получение стиля для кнопки по уровню"""
        styles = {
            "primary": """
                QPushButton {
                    background-color: #114F99;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    font-family: 'Anonymous Pro';
                    font-size: 12px;
                    font-weight: bold;
                    padding: 6px 12px;
                }
                QPushButton:hover { background-color: #0B3D73; }
            """,
            "success": """
                QPushButton {
                    background-color: #28A745;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    font-family: 'Anonymous Pro';
                    font-size: 12px;
                    font-weight: bold;
                    padding: 6px 12px;
                }
                QPushButton:hover { background-color: #218838; }
            """,
            "danger": """
                QPushButton {
                    background-color: #DC3545;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    font-family: 'Anonymous Pro';
                    font-size: 12px;
                    font-weight: bold;
                    padding: 6px 12px;
                }
                QPushButton:hover { background-color: #C82333; }
            """,
            "outline": """
                QPushButton {
                    background-color: transparent;
                    color: #114F99;
                    border: 1px solid #114F99;
                    border-radius: 6px;
                    font-family: 'Anonymous Pro';
                    font-size: 12px;
                    padding: 6px 12px;
                }
                QPushButton:hover { background-color: rgba(17, 79, 153, 0.1); }
            """
        }
        return styles.get(level, styles["primary"])

    def _tab_style(self) -> str:
        """Стиль для вкладок"""
        return """
            QTabWidget::pane {
                border: 1px solid #E5E9F0;
                border-radius: 10px;
                background-color: white;
            }
            QTabBar::tab {
                font-family: 'Anonymous Pro';
                font-size: 13px;
                padding: 8px 16px;
                background-color: #F5F7FA;
                border-radius: 6px;
                margin-right: 4px;
            }
            QTabBar::tab:selected {
                background-color: #114F99;
                color: white;
            }
        """

    # ==================== Профиль ====================

    def create_profile_page(self) -> QWidget:
        """Создание страницы профиля пользователя"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        title = QLabel("Мой профиль")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        profile_card = QFrame()
        profile_card.setStyleSheet("QFrame { background-color: white; border-radius: 20px; border: 1px solid #E5E9F0; }")
        card_layout = QHBoxLayout(profile_card)
        card_layout.setContentsMargins(30, 30, 30, 30)
        card_layout.setSpacing(30)

        # Аватар
        avatar_container = self._create_avatar_widget()
        card_layout.addLayout(avatar_container)

        # Информация о пользователе
        info_container = self._create_profile_info_widget()
        card_layout.addLayout(info_container, stretch=1)

        layout.addWidget(profile_card)

        edit_btn = QPushButton("Редактировать профиль")
        edit_btn.setFixedSize(200, 45)
        edit_btn.setStyleSheet(self._button_style("primary"))
        edit_btn.clicked.connect(self._edit_profile)
        layout.addWidget(edit_btn, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addStretch()
        return page

    def _create_avatar_widget(self) -> QVBoxLayout:
        """Создание виджета аватара"""
        avatar_container = QVBoxLayout()
        avatar_container.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.avatar_label = QLabel()
        self.avatar_label.setFixedSize(140, 140)
        self.avatar_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        avatar_path = Path("data/avatars") / f"user_{self.user_id}.png"
        if avatar_path.exists():
            pixmap = QPixmap(str(avatar_path))
            rounded_pixmap = self._make_rounded_pixmap(pixmap, 140)
            self.avatar_label.setPixmap(rounded_pixmap)
            self.avatar_label.setText("")
            self.avatar_label.setStyleSheet("QLabel { background-color: transparent; border-radius: 70px; border: 3px solid #114F99; }")
        else:
            initials = self._get_initials()
            self.avatar_label.setText(initials)
            self.avatar_label.setStyleSheet("""
                QLabel {
                    background-color: #E8F0FE;
                    border-radius: 70px;
                    border: 3px solid #114F99;
                    font-size: 48px;
                    font-weight: bold;
                    color: #114F99;
                }
            """)

        avatar_container.addWidget(self.avatar_label)

        self.change_avatar_btn = QPushButton("Сменить аватар")
        self.change_avatar_btn.setFixedSize(140, 35)
        self.change_avatar_btn.setStyleSheet("""
            QPushButton {
                background-color: #F0F2F5;
                color: #114F99;
                border: none;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
                margin-top: 10px;
            }
            QPushButton:hover { background-color: #E8F0FE; }
        """)
        self.change_avatar_btn.clicked.connect(self._change_avatar)
        avatar_container.addWidget(self.change_avatar_btn)

        return avatar_container

    def _create_profile_info_widget(self) -> QVBoxLayout:
        """Создание виджета с информацией о пользователе"""
        info_container = QVBoxLayout()
        info_container.setSpacing(15)

        fullname = f"{self.user_surname} {self.user_name}"
        if self.user_patronymic:
            fullname += f" {self.user_patronymic}"
        self.profile_fullname = QLabel(fullname)
        self.profile_fullname.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E; font-family: 'Anonymous Pro';")
        info_container.addWidget(self.profile_fullname)

        role_display = {
            "admin": "Администратор", "teacher": "Учитель", "student": "Ученик",
            "parent": "Родитель", "deputy": "Завуч", "security": "Охранник",
            "cashier": "Кассир", "librarian": "Библиотекарь", "director": "Директор", "staff": "Персонал"
        }
        role_text = role_display.get(self.current_role, self.current_role)

        role_id_layout = QHBoxLayout()
        role_id_layout.setSpacing(20)
        role_label = QLabel(role_text)
        role_label.setStyleSheet("font-size: 16px; color: #114F99; font-weight: 500;")
        role_id_layout.addWidget(role_label)
        role_id_layout.addSpacing(10)
        id_label = QLabel(f"ID: {self.user_id}")
        id_label.setStyleSheet("font-size: 16px; color: #6C7A8A;")
        role_id_layout.addWidget(id_label)
        role_id_layout.addStretch()
        info_container.addLayout(role_id_layout)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #E5E9F0; max-height: 1px;")
        info_container.addWidget(line)

        contact_title = QLabel("Контактная информация")
        contact_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1A2C3E; margin-top: 5px;")
        info_container.addWidget(contact_title)

        email_layout = QHBoxLayout()
        email_layout.setSpacing(10)
        email_layout.addWidget(QLabel("Email:"))
        self.profile_email = QLabel(self.user_email if self.user_email else "не указан")
        self.profile_email.setStyleSheet("font-size: 15px; color: #2C3E50;")
        email_layout.addWidget(self.profile_email)
        email_layout.addStretch()
        info_container.addLayout(email_layout)

        phone_layout = QHBoxLayout()
        phone_layout.setSpacing(10)
        phone_layout.addWidget(QLabel("Телефон:"))
        self.profile_phone = QLabel(self.user_phone if self.user_phone else "не указан")
        self.profile_phone.setStyleSheet("font-size: 15px; color: #2C3E50;")
        phone_layout.addWidget(self.profile_phone)
        phone_layout.addStretch()
        info_container.addLayout(phone_layout)

        return info_container

    def _make_rounded_pixmap(self, pixmap: QPixmap, size: int) -> QPixmap:
        """Создание круглой версии изображения"""
        scaled_pixmap = pixmap.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
        rounded = QPixmap(size, size)
        rounded.fill(Qt.GlobalColor.transparent)
        painter = QPainter(rounded)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = QPainterPath()
        path.addEllipse(0, 0, size, size)
        painter.setClipPath(path)
        painter.drawPixmap(0, 0, scaled_pixmap)
        painter.end()
        return rounded

    def _get_initials(self) -> str:
        """Получение инициалов для аватара по умолчанию"""
        initials = ""
        if self.user_name:
            initials += self.user_name[0].upper()
        if self.user_surname:
            initials += self.user_surname[0].upper()
        return initials if initials else "U"

    def _edit_profile(self) -> None:
        """Редактирование профиля пользователя"""
        user_data = {
            "surname": self.user_surname,
            "name": self.user_name,
            "patronymic": self.user_patronymic,
            "email": self.user_email,
            "phone": self.user_phone,
        }
        dialog = EditProfileDialog(user_data, self)
        if dialog.exec():
            new_data = dialog.get_data()
            try:
                result = api_client.update_user(self.user_id, new_data)
                if result:
                    self.user_surname = new_data["surname"]
                    self.user_name = new_data["name"]
                    self.user_patronymic = new_data.get("patronymic")
                    self.user_email = new_data.get("email") or ""
                    self.user_phone = new_data.get("phone") or ""
                    self._update_profile_display()
                    QMessageBox.information(self, "Успех", "Профиль успешно обновлен!")
                else:
                    if hasattr(api_client, 'update_own_profile'):
                        result2 = api_client.update_own_profile(new_data)
                        if result2:
                            self.user_surname = new_data["surname"]
                            self.user_name = new_data["name"]
                            self.user_patronymic = new_data.get("patronymic")
                            self.user_email = new_data.get("email") or ""
                            self.user_phone = new_data.get("phone") or ""
                            self._update_profile_display()
                            QMessageBox.information(self, "Успех", "Профиль успешно обновлен!")
                        else:
                            QMessageBox.warning(self, "Ошибка", "Не удалось обновить профиль")
                    else:
                        QMessageBox.warning(self, "Ошибка", "Не удалось обновить профиль")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _update_profile_display(self) -> None:
        """Обновление отображения профиля"""
        fullname = f"{self.user_surname} {self.user_name}"
        if self.user_patronymic:
            fullname += f" {self.user_patronymic}"
        self.profile_fullname.setText(fullname)
        self.profile_email.setText(self.user_email if self.user_email else "не указан")
        self.profile_phone.setText(self.user_phone if self.user_phone else "не указан")

    def _change_avatar(self) -> None:
        """Смена аватарки"""
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите аватарку", "", "Images (*.png *.jpg *.jpeg *.bmp *.gif)")
        if file_path:
            try:
                avatars_dir = Path("data/avatars")
                avatars_dir.mkdir(parents=True, exist_ok=True)
                new_path = avatars_dir / f"user_{self.user_id}.png"

                pixmap = QPixmap(file_path)
                if pixmap.isNull():
                    QMessageBox.warning(self, "Ошибка", "Не удалось загрузить изображение!")
                    return

                pixmap.save(str(new_path), "PNG")
                rounded_pixmap = self._make_rounded_pixmap(pixmap, 140)
                self.avatar_label.setPixmap(rounded_pixmap)
                self.avatar_label.setText("")
                self.avatar_label.setStyleSheet("QLabel { background-color: transparent; border-radius: 70px; border: 3px solid #114F99; }")
                QMessageBox.information(self, "Успех", "Аватарка успешно обновлена!")
            except Exception as e:
                QMessageBox.warning(self, "Ошибка", f"Не удалось сохранить аватарку: {str(e)}")

    def _on_logout(self) -> None:
        """Обработчик выхода из системы"""
        reply = QMessageBox.question(self, "Выход", "Вы уверены, что хотите выйти?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.logout_signal.emit()
            self.close()

    def closeEvent(self, event) -> None:
        """Обработчик закрытия окна"""
        event.accept()