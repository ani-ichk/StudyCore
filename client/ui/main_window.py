"""Главное окно для администратора - только управление окном"""

import sys
from pathlib import Path
from datetime import datetime

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QPushButton, QLabel, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from server.core.database import SessionLocal
from client.ui.pages.admin_pages import AdminPages


class SideMenuButton(QPushButton):
    """Кастомная кнопка бокового меню"""

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFixedSize(244, 53)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background: rgba(208, 208, 208, 0.21);
                border: 1px solid #8D8080;
                border-radius: 22px;
                font-family: 'Anonymous Pro';
                font-style: normal;
                font-weight: 400;
                font-size: 20px;
                line-height: 20px;
                color: #FFFFFF;
                text-align: center;
            }
            QPushButton:hover {
                background: rgba(208, 208, 208, 0.35);
                border: 1px solid #FFFFFF;
            }
            QPushButton:pressed {
                background: rgba(208, 208, 208, 0.5);
            }
        """)


class AdminMainWindow(QMainWindow):
    """Главное окно администратора"""

    logout_signal = pyqtSignal()

    def __init__(self, user_id: int, user_name: str, user_surname: str):
        super().__init__()
        self.user_id = user_id
        self.user_name = user_name
        self.user_surname = user_surname
        self.db = SessionLocal()

        self.setWindowTitle("STUDY CORE - Административная панель")
        self.setMinimumSize(1200, 700)
        self.resize(1440, 900)

        self.setup_ui()
        self.setup_timer()

    def setup_ui(self):
        """Настройка интерфейса"""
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

        # ===== ВЕРХНЕЕ МЕНЮ =====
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

        # Логотип
        logo_label = QLabel("STUDY CORE")
        logo_label.setStyleSheet("""
            font-family: 'Anonymous Pro';
            font-size: 28px;
            font-weight: bold;
            color: #0B2249;
            letter-spacing: 3px;
        """)
        top_layout.addWidget(logo_label)

        top_layout.addStretch()

        # Приветствие
        welcome_label = QLabel(f"ДОБРО ПОЖАЛОВАТЬ, {self.user_surname.upper()} {self.user_name.upper()}")
        welcome_label.setStyleSheet("""
            font-family: 'Anonymous Pro';
            font-size: 18px;
            color: #114F99;
            font-weight: 500;
        """)
        top_layout.addWidget(welcome_label)

        top_layout.addStretch()

        # Плашка с ролью
        role_badge = QLabel("👑 АДМИНИСТРАТОР")
        role_badge.setFixedSize(227, 44)
        role_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        role_badge.setStyleSheet("""
            QLabel {
                background-color: rgba(208, 208, 208, 0.29);
                border: 1px solid #3498DB;
                border-radius: 22px;
                font-family: 'Anonymous Pro';
                font-size: 12px;
                color: #1A2C3E;
            }
        """)
        top_layout.addWidget(role_badge)

        top_layout.addSpacing(20)

        # Кнопка выхода
        logout_btn = QPushButton("ВЫХОД")
        logout_btn.setFixedSize(96, 44)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(208, 208, 208, 0.52);
                border: 1px solid #3498DB;
                border-radius: 22px;
                font-family: 'Anonymous Pro';
                font-size: 12px;
                color: #1A2C3E;
            }
            QPushButton:hover {
                background-color: rgba(208, 208, 208, 0.7);
            }
        """)
        logout_btn.clicked.connect(self.on_logout)
        top_layout.addWidget(logout_btn)

        main_layout.addWidget(top_menu)

        # ===== ОСНОВНАЯ ЧАСТЬ =====
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # ===== БОКОВОЕ МЕНЮ =====
        side_menu = QFrame()
        side_menu.setFixedWidth(357)
        side_menu.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #114F99, stop:1 #0B2249);
                border: none;
            }
        """)

        side_layout = QVBoxLayout(side_menu)
        side_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side_layout.setSpacing(15)
        side_layout.setContentsMargins(0, 0, 0, 0)

        menu_items = [
            ("Главная", 0),
            ("Пользователи", 1),
            ("Управление школой", 2),
            ("Расписание", 3),
            ("Отчеты", 4),
            ("Настройки системы", 5),
            ("Уведомления", 6)
        ]

        self.menu_buttons = {}
        self.pages = {}

        # Создаем страницы через AdminPages
        admin_pages = AdminPages(self.user_id, self.db)
        self.pages[0] = admin_pages.dashboard_page()
        self.pages[1] = admin_pages.users_page()
        self.pages[2] = admin_pages.school_management_page()
        self.pages[3] = admin_pages.schedule_page()
        self.pages[4] = admin_pages.reports_page()
        self.pages[5] = admin_pages.settings_page()
        self.pages[6] = admin_pages.notifications_page()

        side_layout.addStretch()

        for text, index in menu_items:
            btn = SideMenuButton(text)
            btn.clicked.connect(lambda checked, idx=index: self.switch_page(idx))
            side_layout.addWidget(btn)
            self.menu_buttons[index] = btn
            side_layout.addSpacing(10)

        side_layout.addStretch()
        content_layout.addWidget(side_menu)

        # ===== ОСНОВНОЙ КОНТЕНТ =====
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("""
            QStackedWidget {
                background-color: #F5F7FA;
                border: none;
            }
        """)

        for widget in self.pages.values():
            self.content_stack.addWidget(widget)

        content_layout.addWidget(self.content_stack, stretch=1)
        main_layout.addLayout(content_layout)

        self.switch_page(0)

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
                            font-size: 20px;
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
                            font-size: 20px;
                            color: #FFFFFF;
                            text-align: center;
                        }
                    """)

    def setup_timer(self):
        """Таймер для обновления времени"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_datetime)
        self.timer.start(1000)

    def update_datetime(self):
        """Обновление даты и времени"""
        pass

    def on_logout(self):
        """Выход из системы"""
        reply = QMessageBox.question(
            self, "Выход", "Вы уверены, что хотите выйти?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.close()
            self.logout_signal.emit()
            self.close()

    def closeEvent(self, event):
        self.db.close()
        event.accept()