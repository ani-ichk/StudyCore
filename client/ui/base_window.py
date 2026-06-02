"""Базовый класс для всех окон с единым дизайном"""

from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget, QPushButton, QLabel, QFrame, QMessageBox, QComboBox, QFileDialog, QGroupBox, QFormLayout, QGridLayout
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap, QPainter, QBrush, QColor, QFont, QBitmap
from datetime import datetime
from pathlib import Path
import shutil


# Конфигурация меню для каждой роли
ROLE_MENU_CONFIG = {
    "admin": {
        "name": "Администратор",
        "icon": "👑",
        "menu_items": [
            ("Главная", 0),
            ("Пользователи", 1),
            ("Пропускная система", 2),
            ("Ключница", 3),
            ("Кошелек", 4),
            ("Отчеты", 5),
            ("Настройки", 6),
            ("Уведомления", 7),
            ("Мой профиль", 8)
        ]
    },
    "teacher": {
        "name": "Учитель",
        "icon": "👩‍🏫",
        "menu_items": [
            ("Пропускная система", 0),
            ("Электронный дневник", 1),
            ("Питание", 2),
            ("Расписание", 3),
            ("Мой класс", 4),
            ("Настройки", 5),
            ("Мой профиль", 6)
        ]
    },
    "student": {
        "name": "Ученик",
        "icon": "🧑‍🎓",
        "menu_items": [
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
    },
    "parent": {
        "name": "Родитель",
        "icon": "👪",
        "menu_items": [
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
    },
    "deputy": {
        "name": "Завуч",
        "icon": "📋",
        "menu_items": [
            ("Пропускная система", 0),
            ("Расписание", 1),
            ("Классы", 2),
            ("Отчеты", 3),
            ("Питание", 4),
            ("Настройки", 5),
            ("Уведомления", 6),
            ("Мой профиль", 7)
        ]
    },
    "security": {
        "name": "Охранник",
        "icon": "🛡️",
        "menu_items": [
            ("Пропускная система", 0),
            ("Ключница", 1),
            ("Настройки", 2),
            ("Мой профиль", 3)
        ]
    },
    "cashier": {
        "name": "Кассир",
        "icon": "💳",
        "menu_items": [
            ("Терминал оплаты", 0),
            ("Пропускная система", 1),
            ("История операций", 2),
            ("Управление меню", 3),
            ("Отчеты", 4),
            ("Настройки", 5),
            ("Мой профиль", 6)
        ]
    },
    "librarian": {
        "name": "Библиотекарь",
        "icon": "📚",
        "menu_items": [
            ("Выдача/возврат", 0),
            ("Пропускная система", 1),
            ("Каталог книг", 2),
            ("Должники", 3),
            ("Настройки", 4),
            ("Мой профиль", 5)
        ]
    },
    "director": {
        "name": "Директор",
        "icon": "🎓",
        "menu_items": [
            ("Главная", 0),
            ("Пропускная система", 1),
            ("Отчеты", 2),
            ("Сотрудники", 3),
            ("Школа", 4),
            ("Настройки", 5),
            ("Мой профиль", 6)
        ]
    },
    "staff": {
        "name": "Персонал",
        "icon": "🔧",
        "menu_items": [
            ("Пропускная система", 0),
            ("Мои задачи", 1),
            ("Заявки", 2),
            ("Настройки", 3),
            ("Мой профиль", 4)
        ]
    }
}


class BaseMainWindow(QMainWindow):
    """Базовый класс для всех окон с единым дизайном"""

    logout_signal = pyqtSignal()
    role_changed = pyqtSignal(str)

    def __init__(self, user_id: int, user_name: str, user_surname: str,
                 current_role: str, available_roles: list,
                 email: str = "", phone: str = ""):
        super().__init__()
        self.user_id = user_id
        self.user_name = user_name
        self.user_surname = user_surname
        self.user_email = email
        self.user_phone = phone
        self.current_role = current_role
        self.available_roles = available_roles
        self.role_config = ROLE_MENU_CONFIG.get(current_role, ROLE_MENU_CONFIG["student"])
        self.pages = {}
        self.menu_buttons = {}

        self.setWindowTitle(f"STUDY CORE - {self.role_config['name']}")
        self.setMinimumSize(1200, 700)
        self.resize(1440, 900)

        self.setup_base_ui()

    def setup_base_ui(self):
        """Настройка единого интерфейса"""
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        central_widget.setStyleSheet("""
            #centralWidget {
                background-color: #F5F7FA;
            }
        """)
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        top_menu = self.create_top_menu()
        main_layout.addWidget(top_menu)

        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        side_menu = self.create_side_menu()
        content_layout.addWidget(side_menu)

        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("""
            QStackedWidget {
                background-color: #F5F7FA;
                border: none;
            }
        """)
        content_layout.addWidget(self.content_stack, stretch=1)
        main_layout.addLayout(content_layout)

    def create_top_menu(self):
        """Создание верхнего меню"""
        top_menu = QFrame()
        top_menu.setFixedHeight(70)
        top_menu.setStyleSheet("""
            QFrame {
                background: linear-gradient(268.25deg, rgba(237, 241, 244, 0) 94.57%, rgba(202, 211, 220, 0.2) 95.61%),
                            linear-gradient(88.47deg, #EDF1F4 9.26%, rgba(202, 211, 220, 0.7) 11.53%);
                box-shadow: 0px 4px 36px rgba(0, 0, 0, 0.25);
                border: none;
            }
        """)

        top_layout = QHBoxLayout(top_menu)
        top_layout.setContentsMargins(30, 0, 30, 0)

        logo_label = QLabel("STUDY CORE")
        logo_label.setStyleSheet("font-family: 'Anonymous Pro'; font-size: 28px; font-weight: bold; color: #0B2249; letter-spacing: 3px;")
        top_layout.addWidget(logo_label)

        top_layout.addStretch()

        welcome_label = QLabel(f"ДОБРО ПОЖАЛОВАТЬ, {self.user_surname.upper()} {self.user_name.upper()}")
        welcome_label.setStyleSheet("font-family: 'Anonymous Pro'; font-size: 18px; color: #114F99; font-weight: 500;")
        top_layout.addWidget(welcome_label)

        top_layout.addStretch()

        # Выбор роли
        if len(self.available_roles) > 1:
            role_frame = QFrame()
            role_frame.setFixedSize(120, 45)
            role_frame.setStyleSheet("""
                QFrame {
                    background: rgba(208, 208, 208, 0.29);
                    border: 1px solid #3498DB;
                    border-radius: 22px;
                }
            """)
            role_layout = QHBoxLayout(role_frame)
            role_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            role_layout.setContentsMargins(0, 0, 0, 0)

            self.role_selector = QComboBox()
            self.role_selector.setStyleSheet("""
                QComboBox {
                    background: transparent;
                    border: none;
                    font-family: 'Anonymous Pro';
                    font-size: 13px;
                    color: #3498DB;
                    padding: 10px;
                }
                QComboBox::drop-down {
                    border: none;
                }
                QComboBox QAbstractItemView {
                    background-color: white;
                    border: 1px solid #3498DB;
                    border-radius: 8px;
                    selection-background-color: #114F99;
                    selection-color: white;
                }
            """)

            role_names = {
                "admin": "Администратор",
                "teacher": "Учитель",
                "student": "Ученик",
                "parent": "Родитель",
                "deputy": "Завуч",
                "security": "Охранник",
                "cashier": "Кассир",
                "librarian": "Библиотекарь",
                "director": "Директор",
                "staff": "Персонал"
            }

            for role in self.available_roles:
                display_name = role_names.get(role, role)
                self.role_selector.addItem(display_name, role)

            current_index = self.role_selector.findData(self.current_role)
            if current_index >= 0:
                self.role_selector.setCurrentIndex(current_index)

            self.role_selector.currentIndexChanged.connect(self.on_role_changed)
            role_layout.addWidget(self.role_selector)
            top_layout.addWidget(role_frame)
        else:
            role_badge = QLabel(f"{self.role_config['icon']} {self.role_config['name']}")
            role_badge.setFixedSize(180, 44)
            role_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            role_badge.setStyleSheet("""
                QLabel {
                    background: rgba(208, 208, 208, 0.29);
                    border: 1px solid #3498DB;
                    border-radius: 22px;
                    font-family: 'Anonymous Pro';
                    font-size: 13px;
                    color: #3498DB;
                }
            """)
            top_layout.addWidget(role_badge)

        # Кнопка выхода
        logout_btn = QPushButton("Выход")
        logout_btn.setFixedSize(96, 44)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setStyleSheet("""
            QPushButton {
                background: rgba(208, 208, 208, 0.29);
                border: 1px solid #66001F;
                border-radius: 22px;
                font-family: 'Anonymous Pro';
                font-size: 13px;
                color: #66001F;
            }
            QPushButton:hover {
                background: rgba(208, 208, 208, 0.5);
            }
        """)
        logout_btn.clicked.connect(self.on_logout)
        top_layout.addWidget(logout_btn)

        return top_menu

    def on_role_changed(self, index):
        """Обработка смены роли"""
        if hasattr(self, 'role_selector'):
            new_role = self.role_selector.itemData(index)
            if new_role and new_role != self.current_role:
                print(f"BaseMainWindow: смена роли с {self.current_role} на {new_role}")
                self.role_changed.emit(new_role)

    def create_side_menu(self):
        """Создание бокового меню"""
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

        for text, index in self.role_config["menu_items"]:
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

    def switch_page(self, index):
        """Переключение страницы"""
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

    def create_profile_page(self):
        """Создание страницы профиля пользователя"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)

        title = QLabel("Мой профиль")
        title.setStyleSheet("font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        info_group = QGroupBox("Основная информация")
        info_group.setStyleSheet(self._group_style())
        info_layout = QGridLayout(info_group)
        info_layout.setSpacing(15)

        self.avatar_label = QLabel()
        self.avatar_label.setFixedSize(120, 120)
        self.avatar_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.avatar_label.setStyleSheet("background-color: #E8F0FE; border-radius: 60px;")

        avatar_path = Path("data/avatars") / f"user_{self.user_id}.png"
        if avatar_path.exists():
            pixmap = QPixmap(str(avatar_path))
            scaled_pixmap = pixmap.scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                          Qt.TransformationMode.SmoothTransformation)
            mask = QBitmap(120, 120)
            mask.fill(Qt.GlobalColor.white)
            painter = QPainter(mask)
            painter.setBrush(Qt.GlobalColor.black)
            painter.drawEllipse(0, 0, 120, 120)
            painter.end()
            scaled_pixmap.setMask(mask)
            self.avatar_label.setPixmap(scaled_pixmap)
            self.avatar_label.setText("")
        else:
            self.avatar_label.setText("👤")
            self.avatar_label.setStyleSheet("font-size: 48px; background-color: #E8F0FE; border-radius: 60px;")

        info_layout.addWidget(self.avatar_label, 0, 0, 3, 1)

        change_avatar_btn = QPushButton("Сменить аватар")
        change_avatar_btn.setFixedSize(120, 30)
        change_avatar_btn.setStyleSheet("background-color: #114F99; color: white; border-radius: 8px; font-size: 11px;")
        change_avatar_btn.clicked.connect(self.change_avatar)
        info_layout.addWidget(change_avatar_btn, 3, 0)

        self.profile_name = QLabel(f"{self.user_surname} {self.user_name}")
        self.profile_name.setStyleSheet("font-size: 18px; font-weight: bold; color: #1A2C3E;")
        info_layout.addWidget(self.profile_name, 0, 1)

        self.profile_role = QLabel(f"Роль: {self.role_config['name']} {self.role_config['icon']}")
        self.profile_role.setStyleSheet("font-size: 14px; color: #6C7A8A;")
        info_layout.addWidget(self.profile_role, 1, 1)

        self.profile_id = QLabel(f"ID: {self.user_id}")
        self.profile_id.setStyleSheet("font-size: 14px; color: #6C7A8A;")
        info_layout.addWidget(self.profile_id, 2, 1)

        info_layout.setColumnStretch(1, 1)
        layout.addWidget(info_group)

        contact_group = QGroupBox("Контактная информация")
        contact_group.setStyleSheet(self._group_style())
        contact_layout = QFormLayout(contact_group)
        contact_layout.setSpacing(12)

        self.email_label = QLabel(self.user_email if self.user_email else "не указан")
        self.email_label.setStyleSheet("font-size: 14px; color: #1A2C3E;")
        contact_layout.addRow("Email:", self.email_label)

        self.phone_label = QLabel(self.user_phone if self.user_phone else "не указан")
        self.phone_label.setStyleSheet("font-size: 14px; color: #1A2C3E;")
        contact_layout.addRow("Телефон:", self.phone_label)

        layout.addWidget(contact_group)

        extra_group = QGroupBox("Дополнительная информация")
        extra_group.setStyleSheet(self._group_style())
        extra_layout = QVBoxLayout(extra_group)

        if self.current_role == "student":
            extra_layout.addWidget(QLabel("Класс: 5А"))
            extra_layout.addWidget(QLabel("Классный руководитель: Иванова Мария Сергеевна"))
        elif self.current_role == "teacher":
            extra_layout.addWidget(QLabel("Предметы: Математика, Информатика"))
            extra_layout.addWidget(QLabel("Квалификация: Высшая категория"))
            extra_layout.addWidget(QLabel("Стаж работы: 10 лет"))
        elif self.current_role == "parent":
            extra_layout.addWidget(QLabel("Дети: Иванов Алексей (5А класс)"))

        layout.addWidget(extra_group)

        warning = QLabel("⚠️ ТЕСТОВЫЕ ДАННЫЕ: для реальной работы подключите БД")
        warning.setStyleSheet("color: #FFA500; font-size: 11px; margin-top: 20px;")
        layout.addWidget(warning)

        layout.addStretch()
        return page

    def change_avatar(self):
        """Смена аватарки"""
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите аватарку", "", "Images (*.png *.jpg *.jpeg *.bmp *.gif)")
        if file_path:
            try:
                avatars_dir = Path("data/avatars")
                avatars_dir.mkdir(exist_ok=True)
                new_path = avatars_dir / f"user_{self.user_id}.png"
                shutil.copy2(file_path, new_path)

                pixmap = QPixmap(str(new_path))
                scaled_pixmap = pixmap.scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                              Qt.TransformationMode.SmoothTransformation)
                mask = QBitmap(120, 120)
                mask.fill(Qt.GlobalColor.white)
                painter = QPainter(mask)
                painter.setBrush(Qt.GlobalColor.black)
                painter.drawEllipse(0, 0, 120, 120)
                painter.end()
                scaled_pixmap.setMask(mask)

                self.avatar_label.setPixmap(scaled_pixmap)
                self.avatar_label.setText("")
                self.avatar_label.setStyleSheet("border-radius: 60px;")

                QMessageBox.information(self, "Успех", "Аватарка успешно обновлена!")
            except Exception as e:
                QMessageBox.warning(self, "Ошибка", f"Не удалось сохранить аватарку: {str(e)}")

    def on_logout(self):
        """Выход из системы"""
        reply = QMessageBox.question(self, "Выход", "Вы уверены, что хотите выйти?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.logout_signal.emit()
            self.close()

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
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """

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

    def _button_style_danger(self):
        return """
            QPushButton {
                background-color: #DC3545;
                color: white;
                border: none;
                border-radius: 8px;
                font-family: 'Anonymous Pro';
                font-size: 13px;
                font-weight: bold;
                padding: 8px 15px;
            }
            QPushButton:hover { background-color: #C82333; }
        """

    def _button_style_outline(self):
        return """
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

    def closeEvent(self, event):
        event.accept()