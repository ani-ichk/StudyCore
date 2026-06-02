"""Уведомления - единый компонент для всех ролей"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from datetime import datetime, timedelta


class NotificationWidget(QFrame):
    """Виджет одного уведомления"""

    def __init__(self, notification: dict, parent=None):
        super().__init__(parent)
        self.notification = notification
        self.setup_ui()

    def setup_ui(self):
        bg_color = "#F8F9FA" if self.notification["is_read"] else "#E8F0FE"
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 1px solid #E5E9F0;
                border-radius: 12px;
            }}
        """)
        self.setMinimumHeight(70)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)

        # Иконка
        icon_map = {
            "grade": "📝",
            "meal": "🍽️",
            "attendance": "🚪",
            "library": "📚",
            "pass": "🪪",
            "general": "📌"
        }
        icon = icon_map.get(self.notification["type"], "📌")
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 20px;")
        layout.addWidget(icon_label)

        # Текст
        text_layout = QVBoxLayout()
        message_label = QLabel(self.notification["message"])
        message_label.setStyleSheet("font-size: 14px;")
        message_label.setWordWrap(True)
        text_layout.addWidget(message_label)

        time_label = QLabel(self.notification["date"].strftime("%d.%m.%Y %H:%M"))
        time_label.setStyleSheet("font-size: 11px; color: #999;")
        text_layout.addWidget(time_label)

        layout.addLayout(text_layout, stretch=1)

        # Кнопка "Прочитано"
        if not self.notification["is_read"]:
            mark_btn = QPushButton("✓")
            mark_btn.setFixedSize(30, 30)
            mark_btn.setCursor(Qt.CursorShape.PointingHandCursor)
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
            mark_btn.clicked.connect(self.mark_as_read)
            layout.addWidget(mark_btn)

    def mark_as_read(self):
        """Отметить как прочитанное"""
        # TODO: Обновить в БД
        self.setStyleSheet("""
            QFrame {
                background-color: #F8F9FA;
                border: 1px solid #E5E9F0;
                border-radius: 12px;
            }
        """)
        # Удаляем кнопку
        for child in self.findChildren(QPushButton):
            child.deleteLater()


class NotificationsWidget(QWidget):
    """Виджет уведомлений"""

    def __init__(self, user_id: int, user_role: str, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.user_role = user_role

        self.setup_ui()
        self.load_notifications()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Заголовок с кнопкой "Все прочитано"
        header_layout = QHBoxLayout()
        title = QLabel("🔔 Уведомления")
        title.setStyleSheet("font-size: 24px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        mark_all_btn = QPushButton("✓ Отметить все как прочитанные")
        mark_all_btn.setFixedSize(200, 30)
        mark_all_btn.setStyleSheet("background-color: #114F99; color: white; border-radius: 8px;")
        mark_all_btn.clicked.connect(self.mark_all_as_read)
        header_layout.addWidget(mark_all_btn)

        layout.addLayout(header_layout)

        # Скролл-область для уведомлений
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.notifications_widget = QWidget()
        self.notifications_layout = QVBoxLayout(self.notifications_widget)
        self.notifications_layout.setSpacing(10)

        scroll.setWidget(self.notifications_widget)
        layout.addWidget(scroll)

        # Предупреждение о тестовых данных
        warning = QLabel("⚠️ ТЕСТОВЫЕ ДАННЫЕ: для реальной работы подключите БД")
        warning.setStyleSheet("color: #FFA500; font-size: 11px;")
        layout.addWidget(warning)

    def load_notifications(self):
        """Загрузка уведомлений"""
        # TODO: Загружать из БД

        # ТЕСТОВЫЕ ДАННЫЕ
        test_notifications = [
            {"type": "grade", "message": "Вы получили оценку 5 по математике",
             "date": datetime.now() - timedelta(hours=2), "is_read": False},
            {"type": "meal", "message": "Ваш баланс питания пополнен на 500 руб.",
             "date": datetime.now() - timedelta(days=1), "is_read": True},
            {"type": "attendance", "message": "Зафиксировано опоздание 08.05.2024",
             "date": datetime.now() - timedelta(days=2), "is_read": False},
            {"type": "library", "message": "Срок возврата книги 'Мастер и Маргарита' истекает 20.05.2024",
             "date": datetime.now() - timedelta(days=3), "is_read": False},
            {"type": "general", "message": "Завтра в 18:00 родительское собрание в актовом зале",
             "date": datetime.now() - timedelta(days=4), "is_read": True},
        ]

        # Очищаем старые уведомления
        for i in reversed(range(self.notifications_layout.count())):
            widget = self.notifications_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        for notif in test_notifications:
            widget = NotificationWidget(notif)
            self.notifications_layout.addWidget(widget)

        self.notifications_layout.addStretch()

    def mark_all_as_read(self):
        """Отметить все уведомления как прочитанные"""
        # TODO: Обновить в БД
        QMessageBox.information(self, "Успех", "Все уведомления отмечены как прочитанные")
        self.load_notifications()