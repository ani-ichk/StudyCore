"""Виджет уведомлений для просмотра и отметки прочитанных"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFrame, QScrollArea, QMessageBox, QHBoxLayout
from PyQt6.QtCore import Qt
from datetime import datetime

from client.api_client import api_client


class NotificationsWidget(QWidget):
    """Виджет для отображения и управления уведомлениями пользователя"""

    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка пользовательского интерфейса"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        # Панель действий
        actions_layout = QHBoxLayout()

        mark_all_btn = QPushButton("Отметить все как прочитанные")
        mark_all_btn.setStyleSheet(self._button_style("primary"))
        mark_all_btn.clicked.connect(self._mark_all_read)
        actions_layout.addWidget(mark_all_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self.load_notifications)
        actions_layout.addWidget(refresh_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        # Область с уведомлениями
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.notif_widget = QWidget()
        self.notif_layout = QVBoxLayout(self.notif_widget)
        self.notif_layout.setSpacing(10)
        self.notif_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.notif_widget)
        layout.addWidget(scroll)

        self.load_notifications()

    def load_notifications(self) -> None:
        """Загрузка и отображение уведомлений с правильной очисткой"""

        # Правильная очистка всех виджетов из layout
        while self.notif_layout.count():
            item = self.notif_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

        try:
            notifications = api_client.get_notifications()

            if not notifications:
                empty = QLabel("Нет уведомлений")
                empty.setStyleSheet("color: #6C7A8A; font-size: 14px; padding: 20px;")
                empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.notif_layout.addWidget(empty)
                return

            for n in notifications:
                frame = self._create_notification_frame(n)
                self.notif_layout.addWidget(frame)

            self.notif_layout.addStretch()

        except Exception as e:
            print(f"Load notifications error: {e}")
            error_label = QLabel(f"Ошибка загрузки уведомлений: {str(e)}")
            error_label.setStyleSheet("color: #DC3545; font-size: 14px; padding: 20px;")
            error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.notif_layout.addWidget(error_label)

    def _clear_layout(self, layout) -> None:
        """Рекурсивная очистка layout"""
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

    def _create_notification_frame(self, notification: dict) -> QFrame:
        """Создание фрейма для одного уведомления"""
        frame = QFrame()
        bg = "#E8F0FE" if not notification.get("is_read", False) else "#F8F9FA"
        frame.setStyleSheet(f"QFrame {{ background-color: {bg}; border: 1px solid #E5E9F0; border-radius: 12px; }}")
        frame.setMinimumHeight(70)

        frame_layout = QHBoxLayout(frame)
        frame_layout.setContentsMargins(15, 10, 15, 10)

        # Иконка типа уведомления
        icon_map = {
            "ATTENDANCE": "🚪", "GRADE": "📝", "LIBRARY": "📚",
            "SCHEDULE": "📅", "MEAL": "🍽️", "GENERAL": "📌"
        }
        icon = icon_map.get(notification.get("type", ""), "📌")
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 24px;")
        frame_layout.addWidget(icon_label)

        # Текст уведомления
        text_layout = QVBoxLayout()
        msg_label = QLabel(notification.get("message", ""))
        msg_label.setStyleSheet("font-size: 13px; font-weight: 500;")
        msg_label.setWordWrap(True)
        text_layout.addWidget(msg_label)

        time_label = QLabel(notification.get("created_at", ""))
        try:
            dt = datetime.fromisoformat(notification.get("created_at", "").replace('Z', '+00:00'))
            time_label.setText(dt.strftime("%d.%m.%Y %H:%M"))
        except:
            pass
        time_label.setStyleSheet("font-size: 11px; color: #999;")
        text_layout.addWidget(time_label)

        frame_layout.addLayout(text_layout, stretch=1)

        # Кнопка отметки прочитанного
        if not notification.get("is_read", False):
            mark_btn = QPushButton("✓")
            mark_btn.setFixedSize(30, 30)
            mark_btn.setStyleSheet(
                "background-color: #28A745; color: white; border: none; border-radius: 15px; font-size: 14px;")
            mark_btn.clicked.connect(lambda checked, nid=notification.get("id"): self._mark_read(nid))
            frame_layout.addWidget(mark_btn)

        return frame

    def _mark_read(self, notification_id: int) -> None:
        """Отметка уведомления как прочитанного"""
        try:
            if api_client.mark_notification_read(notification_id):
                self.load_notifications()
        except Exception as e:
            print(f"Mark read error: {e}")

    def _mark_all_read(self) -> None:
        """Отметка всех уведомлений как прочитанных"""
        try:
            if api_client.mark_all_notifications_read():
                self.load_notifications()
                QMessageBox.information(self, "Успех", "Все уведомления отмечены как прочитанные")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось отметить уведомления")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка: {str(e)}")

    def _button_style(self, level: str = "primary") -> str:
        """Стиль для кнопки"""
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