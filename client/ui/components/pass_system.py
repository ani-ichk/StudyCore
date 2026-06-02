"""Пропускная система - единый компонент для всех ролей"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox,
    QLineEdit, QComboBox, QDateTimeEdit, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, QDateTime, pyqtSignal
from PyQt6.QtGui import QColor
from datetime import datetime, timedelta


# TODO: В реальном приложении импортировать из БД
# from server.crud.read_methods import get_attendance_logs, get_user_by_id


class PassSystemWidget(QWidget):
    """Виджет пропускной системы"""

    def __init__(self, user_id: int, user_role: str, is_admin: bool = False, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.user_role = user_role
        self.is_admin = is_admin  # Может ли пользователь управлять пропусками других

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Заголовок
        title = QLabel("🚪 Пропускная система")
        title.setStyleSheet("font-size: 24px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        # Поиск (только для админов)
        if self.is_admin:
            search_group = QGroupBox("Поиск")
            search_group.setStyleSheet(self._group_style())
            search_layout = QHBoxLayout(search_group)

            self.search_input = QLineEdit()
            self.search_input.setPlaceholderText("Введите ID или ФИО")
            self.search_input.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px;")
            search_layout.addWidget(self.search_input)

            search_btn = QPushButton("🔍 Найти")
            search_btn.setFixedSize(100, 30)
            search_btn.setStyleSheet("background-color: #114F99; color: white; border-radius: 8px;")
            search_btn.clicked.connect(self.search_user)
            search_layout.addWidget(search_btn)

            layout.addWidget(search_group)

        # Статистика
        stats_group = QGroupBox("Статистика за сегодня")
        stats_group.setStyleSheet(self._group_style())
        stats_layout = QHBoxLayout(stats_group)

        self.present_today_label = QLabel("✅ Вошли сегодня: 0")
        self.present_today_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #28A745;")
        stats_layout.addWidget(self.present_today_label)

        self.absent_today_label = QLabel("❌ Не пришли: 0")
        self.absent_today_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #DC3545;")
        stats_layout.addWidget(self.absent_today_label)

        self.late_today_label = QLabel("⏰ Опоздали: 0")
        self.late_today_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFA500;")
        stats_layout.addWidget(self.late_today_label)

        layout.addWidget(stats_group)

        # Таблица посещаемости
        self.attendance_table = QTableWidget()
        self.attendance_table.setColumnCount(5)
        self.attendance_table.setHorizontalHeaderLabels(
            ["Дата и время", "Пользователь", "Роль", "Событие", "Примечание"])
        self.attendance_table.setStyleSheet(self._table_style())
        self.attendance_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.attendance_table)

        # Кнопка экспорта
        export_btn = QPushButton("📎 Экспорт отчета")
        export_btn.setFixedSize(150, 35)
        export_btn.setStyleSheet("background-color: #28A745; color: white; border-radius: 8px;")
        export_btn.clicked.connect(self.export_report)
        layout.addWidget(export_btn)

        # Предупреждение о тестовых данных
        warning = QLabel("⚠️ ТЕСТОВЫЕ ДАННЫЕ: для реальной работы подключите БД")
        warning.setStyleSheet("color: #FFA500; font-size: 11px;")
        layout.addWidget(warning)

    def load_data(self):
        """Загрузка данных посещаемости"""
        # TODO: Загружать из БД
        # logs = get_attendance_logs()

        # ТЕСТОВЫЕ ДАННЫЕ
        test_logs = [
            {"datetime": datetime.now() - timedelta(hours=2), "user": "Иванов Алексей", "role": "Ученик",
             "event": "Вход", "note": ""},
            {"datetime": datetime.now() - timedelta(hours=1, minutes=30), "user": "Петрова Дарья", "role": "Ученик",
             "event": "Вход", "note": "Опоздание 5 мин"},
            {"datetime": datetime.now() - timedelta(hours=1), "user": "Иванова М.С.", "role": "Учитель",
             "event": "Вход", "note": ""},
            {"datetime": datetime.now() - timedelta(minutes=30), "user": "Иванов И.И.", "role": "Родитель",
             "event": "Вход", "note": ""},
        ]

        self.attendance_table.setRowCount(len(test_logs))
        for i, log in enumerate(test_logs):
            self.attendance_table.setItem(i, 0, QTableWidgetItem(log["datetime"].strftime("%d.%m.%Y %H:%M")))
            self.attendance_table.setItem(i, 1, QTableWidgetItem(log["user"]))
            self.attendance_table.setItem(i, 2, QTableWidgetItem(log["role"]))

            event_item = QTableWidgetItem("🟢 " + log["event"] if log["event"] == "Вход" else "🔴 " + log["event"])
            if "Опоздание" in log["note"]:
                event_item.setForeground(QColor("#FFA500"))
            elif log["event"] == "Вход":
                event_item.setForeground(QColor("#28A745"))
            else:
                event_item.setForeground(QColor("#DC3545"))
            self.attendance_table.setItem(i, 3, event_item)

            self.attendance_table.setItem(i, 4, QTableWidgetItem(log["note"] or "-"))

        # Статистика
        self.present_today_label.setText(f"✅ Вошли сегодня: {len(test_logs)}")
        self.absent_today_label.setText("❌ Не пришли: 150")
        self.late_today_label.setText("⏰ Опоздали: 1")

    def search_user(self):
        """Поиск пользователя (только для админов)"""
        search_text = self.search_input.text().strip()
        if not search_text:
            return

        # TODO: Реализовать поиск в БД
        QMessageBox.information(self, "Поиск", f"Поиск пользователя: {search_text}\n(Функция в разработке)")

    def export_report(self):
        """Экспорт отчета"""
        QMessageBox.information(self, "Экспорт", "Функция экспорта отчета в разработке")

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
                font-size: 14px;
                font-weight: bold;
                border: 1px solid #E5E9F0;
                border-radius: 12px;
                background-color: white;
                padding-top: 15px;
                margin-top: 10px;
            }
        """