"""Виджет управления уведомлениями для администратора"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGroupBox,
    QComboBox, QLineEdit, QTextEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox
)
from PyQt6.QtCore import Qt
from datetime import datetime

from client.api_client import api_client


class AdminNotificationsWidget(QWidget):
    """Виджет для создания и отправки уведомлений (для администратора)"""

    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка пользовательского интерфейса"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        title = QLabel("Управление уведомлениями")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        # Группа создания уведомления
        create_group = QGroupBox("Создать новое уведомление")
        create_group.setStyleSheet(self._group_style())
        create_layout = QVBoxLayout(create_group)

        # Выбор получателей
        recipients_layout = QHBoxLayout()
        recipients_layout.addWidget(QLabel("Получатели:"))

        self.notif_role_combo = QComboBox()
        self.notif_role_combo.addItems([
            "Все пользователи", "Только ученики", "Только учителя",
            "Только родители", "Только персонал", "Только администраторы",
            "Конкретный пользователь"
        ])
        self.notif_role_combo.currentIndexChanged.connect(self._on_recipient_changed)
        recipients_layout.addWidget(self.notif_role_combo)

        self.notif_user_combo = QComboBox()
        self.notif_user_combo.setVisible(False)
        self.notif_user_combo.setMinimumWidth(200)
        self._load_users_to_combo()
        recipients_layout.addWidget(self.notif_user_combo)

        recipients_layout.addStretch()
        create_layout.addLayout(recipients_layout)

        # Выбор типа уведомления
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("Тип уведомления:"))
        self.notif_type_combo = QComboBox()
        self.notif_type_combo.addItems([
            "Общее", "Оценки", "Расписание", "Питание", "Библиотека", "Посещаемость", "Ключи"
        ])
        type_layout.addWidget(self.notif_type_combo)
        type_layout.addStretch()
        create_layout.addLayout(type_layout)

        # Тема уведомления
        self.notif_subject = QLineEdit()
        self.notif_subject.setPlaceholderText("Тема уведомления (необязательно)")
        create_layout.addWidget(QLabel("Тема:"))
        create_layout.addWidget(self.notif_subject)

        # Сообщение
        create_layout.addWidget(QLabel("Сообщение:"))
        self.notif_message = QTextEdit()
        self.notif_message.setPlaceholderText("Введите текст уведомления...")
        self.notif_message.setMinimumHeight(120)
        create_layout.addWidget(self.notif_message)

        # Кнопка отправки
        send_btn_layout = QHBoxLayout()
        send_btn = QPushButton("Отправить уведомление")
        send_btn.setFixedSize(220, 45)
        send_btn.setStyleSheet(self._button_style("success"))
        send_btn.clicked.connect(self._send_notification)
        send_btn_layout.addWidget(send_btn)
        send_btn_layout.addStretch()
        create_layout.addLayout(send_btn_layout)

        layout.addWidget(create_group)

        # Группа истории уведомлений
        history_group = QGroupBox("История отправленных уведомлений")
        history_group.setStyleSheet(self._group_style())
        history_layout = QVBoxLayout(history_group)

        self.notifications_history_table = QTableWidget()
        self.notifications_history_table.setColumnCount(4)
        self.notifications_history_table.setHorizontalHeaderLabels(["Дата", "Тип", "Получатели", "Сообщение"])
        self.notifications_history_table.setStyleSheet(self._table_style())
        self.notifications_history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.notifications_history_table.setMinimumHeight(300)
        history_layout.addWidget(self.notifications_history_table)

        refresh_btn = QPushButton("Обновить историю")
        refresh_btn.setFixedSize(180, 35)
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_notifications_history)
        history_layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addWidget(history_group)
        layout.addStretch()

        self._load_notifications_history()

    def _on_recipient_changed(self, index: int) -> None:
        """Обработчик изменения типа получателя"""
        is_specific_user = self.notif_role_combo.currentText() == "Конкретный пользователь"
        self.notif_user_combo.setVisible(is_specific_user)

    def _load_users_to_combo(self) -> None:
        """Загрузка пользователей для выбора конкретного получателя"""
        try:
            users = api_client.get_users()
            self.notif_user_combo.clear()
            self.notif_user_combo.addItem("-- Выберите пользователя --", None)
            for user in users:
                name = f"{user.get('surname', '')} {user.get('name', '')} (ID: {user.get('id')})"
                self.notif_user_combo.addItem(name, user.get("id"))
        except Exception as e:
            print(f"Load users error: {e}")

    def _send_notification(self) -> None:
        """Отправка уведомления"""
        message = self.notif_message.toPlainText().strip()
        if not message:
            QMessageBox.warning(self, "Ошибка", "Введите текст уведомления!")
            return

        type_map = {
            "Общее": "GENERAL", "Оценки": "GRADE", "Расписание": "SCHEDULE",
            "Питание": "MEAL", "Библиотека": "LIBRARY", "Посещаемость": "ATTENDANCE", "Ключи": "KEYS"
        }
        notif_type = type_map.get(self.notif_type_combo.currentText(), "GENERAL")

        recipient_text = self.notif_role_combo.currentText()
        success_count = 0
        error_count = 0

        try:
            if recipient_text == "Конкретный пользователь":
                user_id = self.notif_user_combo.currentData()
                if user_id:
                    result = api_client.create_notification(user_id, notif_type, message)
                    if result:
                        success_count = 1
                    else:
                        error_count = 1
            else:
                role_map = {
                    "Все пользователи": None, "Только ученики": "student", "Только учителя": "teacher",
                    "Только родители": "parent", "Только персонал": "staff", "Только администраторы": "admin"
                }
                role = role_map.get(recipient_text)

                users = api_client.get_users()
                for user in users:
                    user_roles = user.get("roles", [])
                    if role is None or role in user_roles:
                        result = api_client.create_notification(user.get("id"), notif_type, message)
                        if result:
                            success_count += 1
                        else:
                            error_count += 1

            QMessageBox.information(
                self, "Результат",
                f"Уведомления отправлены!\n\nУспешно: {success_count}\nОшибок: {error_count}"
            )

            self.notif_message.clear()
            self.notif_subject.clear()
            self._load_notifications_history()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при отправке: {str(e)}")

    def _load_notifications_history(self) -> None:
        """Загрузка истории уведомлений"""
        try:
            notifications = api_client.get_notifications()

            self.notifications_history_table.setRowCount(min(len(notifications), 50))

            for i, notif in enumerate(notifications[:50]):
                date_str = notif.get("created_at", "")
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    pass
                self.notifications_history_table.setItem(i, 0, QTableWidgetItem(date_str))

                notif_type = notif.get("type", "GENERAL")
                type_display = {
                    "GENERAL": "Общее", "GRADE": "Оценки", "SCHEDULE": "Расписание",
                    "MEAL": "Питание", "LIBRARY": "Библиотека", "ATTENDANCE": "Посещаемость", "KEYS": "Ключи"
                }.get(notif_type, notif_type)
                self.notifications_history_table.setItem(i, 1, QTableWidgetItem(type_display))

                self.notifications_history_table.setItem(i, 2, QTableWidgetItem("-"))

                message = notif.get("message", "")[:100]
                self.notifications_history_table.setItem(i, 3, QTableWidgetItem(message))

            self.notifications_history_table.resizeColumnsToContents()

        except Exception as e:
            print(f"Load notifications history error: {e}")

    def _group_style(self) -> str:
        """Стиль для группы элементов"""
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

    def _table_style(self) -> str:
        """Стиль для таблицы"""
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

    def _button_style(self, level: str = "primary") -> str:
        """Стиль для кнопки"""
        styles = {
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
        return styles.get(level, styles["outline"])