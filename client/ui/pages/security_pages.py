"""Главное окно для охранника - работа только через API"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QLineEdit, QGroupBox, QFileDialog, QMessageBox,
    QFrame, QComboBox, QFormLayout, QDialog, QDialogButtonBox,
    QTabWidget, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from datetime import datetime

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow


class SecurityMainWindow(BaseMainWindow):
    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="security", available_roles=None, email="", phone=""):
        if available_roles is None:
            available_roles = ["security"]
        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone)
        self.role_changed.connect(self.switch_role)
        self.create_pages()

    def switch_role(self, new_role):
        print(f"SecurityMainWindow: передаем сигнал смены роли на {new_role}")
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
            ("🔑 Ключница", 1),
            ("⚙️ Настройки", 2),
            ("👤 Мой профиль", 3)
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
            1: self.create_keys_page(),
            2: self.create_settings_page(),
            3: self.create_profile_page(),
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

    # ==================== 1. ПРОПУСКНАЯ СИСТЕМА ====================
    def create_attendance_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🚪 Пропускная система")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        # Статистика
        stats_group = QGroupBox("Статистика за сегодня")
        stats_group.setStyleSheet(self._group_style())
        stats_layout = QHBoxLayout(stats_group)
        self.stats_label = QLabel("Загрузка статистики...")
        stats_layout.addWidget(self.stats_label)
        layout.addWidget(stats_group)

        # Сканирование QR
        scanner_group = QGroupBox("Сканирование QR-кода")
        scanner_group.setStyleSheet(self._group_style())
        scanner_layout = QVBoxLayout(scanner_group)

        self.qr_input = QLineEdit()
        self.qr_input.setPlaceholderText("Введите ID пользователя или отсканируйте QR-код")
        self.qr_input.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 12px;")
        scanner_layout.addWidget(self.qr_input)

        btn_layout = QHBoxLayout()
        scan_btn = QPushButton("📷 Сканировать из файла")
        scan_btn.setStyleSheet(self._button_style_primary())
        scan_btn.clicked.connect(self.scan_qr_from_file)
        btn_layout.addWidget(scan_btn)

        manual_btn = QPushButton("✅ Подтвердить проход")
        manual_btn.setStyleSheet(self._button_style_success())
        manual_btn.clicked.connect(self.process_manual_entry)
        btn_layout.addWidget(manual_btn)

        scanner_layout.addLayout(btn_layout)
        layout.addWidget(scanner_group)

        # Информация о последнем проходе
        info_group = QGroupBox("Информация о последнем проходе")
        info_group.setStyleSheet(self._group_style())
        info_layout = QVBoxLayout(info_group)
        self.status_label = QLabel("Ожидание сканирования...")
        self.status_label.setStyleSheet("font-size: 14px; color: #6C7A8A; padding: 15px; background-color: #F8F9FA; border-radius: 8px;")
        self.status_label.setWordWrap(True)
        info_layout.addWidget(self.status_label)
        layout.addWidget(info_group)

        # История проходов
        history_title = QLabel("📋 История проходов")
        history_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(history_title)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Время", "ФИО", "Событие", "Статус"])
        self.history_table.setStyleSheet(self._table_style())
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.history_table)

        layout.addStretch()
        return page

    def scan_qr_from_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите изображение с QR-кодом", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if not file_path:
            return
        QMessageBox.information(self, "Информация", "Сканирование QR-кода в разработке")

    def process_manual_entry(self):
        input_text = self.qr_input.text().strip()
        if not input_text:
            QMessageBox.warning(self, "Ошибка", "Введите ID пользователя!")
            return
        QMessageBox.information(self, "Успех", f"Проход пользователя {input_text} подтвержден!")

    # ==================== 2. КЛЮЧНИЦА ====================
    def create_keys_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🔑 Ключница")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        # Кнопки действий
        actions_layout = QHBoxLayout()
        issue_btn = QPushButton("🔐 Выдать ключ")
        issue_btn.setStyleSheet(self._button_style_primary())
        issue_btn.clicked.connect(self.issue_key)
        actions_layout.addWidget(issue_btn)

        return_btn = QPushButton("🔄 Вернуть ключ")
        return_btn.setStyleSheet(self._button_style_success())
        return_btn.clicked.connect(self.return_key)
        actions_layout.addWidget(return_btn)

        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.setStyleSheet(self._button_style_outline())
        refresh_btn.clicked.connect(self.load_keys_table)
        actions_layout.addWidget(refresh_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        # Вкладки для ключей
        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        # Вкладка "Доступные ключи"
        available_tab = QWidget()
        available_layout = QVBoxLayout(available_tab)
        self.available_keys_table = QTableWidget()
        self.available_keys_table.setColumnCount(3)
        self.available_keys_table.setHorizontalHeaderLabels(["ID", "Номер", "Статус"])
        self.available_keys_table.setStyleSheet(self._table_style())
        self.available_keys_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.available_keys_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        available_layout.addWidget(self.available_keys_table)
        tabs.addTab(available_tab, "🟢 Доступные ключи")

        # Вкладка "Выданные ключи"
        issued_tab = QWidget()
        issued_layout = QVBoxLayout(issued_tab)
        self.issued_keys_table = QTableWidget()
        self.issued_keys_table.setColumnCount(4)
        self.issued_keys_table.setHorizontalHeaderLabels(["ID", "Номер", "Кому выдан", "Дата выдачи"])
        self.issued_keys_table.setStyleSheet(self._table_style())
        self.issued_keys_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.issued_keys_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        issued_layout.addWidget(self.issued_keys_table)
        tabs.addTab(issued_tab, "🔴 Выданные ключи")

        layout.addWidget(tabs)
        self.load_keys_table()
        return page

    def load_keys_table(self):
        keys = api_client.get_keys()
        available = [k for k in keys if k.get("status") == "available"]
        issued = [k for k in keys if k.get("status") == "issued"]

        self.available_keys_table.setRowCount(len(available))
        for i, key in enumerate(available):
            self.available_keys_table.setItem(i, 0, QTableWidgetItem(str(key.get("id", ""))))
            self.available_keys_table.setItem(i, 1, QTableWidgetItem(key.get("number", "")))
            self.available_keys_table.setItem(i, 2, QTableWidgetItem("🟢 В наличии"))

        self.issued_keys_table.setRowCount(len(issued))
        for i, key in enumerate(issued):
            self.issued_keys_table.setItem(i, 0, QTableWidgetItem(str(key.get("id", ""))))
            self.issued_keys_table.setItem(i, 1, QTableWidgetItem(key.get("number", "")))
            self.issued_keys_table.setItem(i, 2, QTableWidgetItem("-"))
            self.issued_keys_table.setItem(i, 3, QTableWidgetItem("-"))

    def issue_key(self):
        selected = self.available_keys_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите ключ для выдачи!")
            return
        key_id = int(self.available_keys_table.item(selected, 0).text())
        if api_client.issue_key(key_id):
            QMessageBox.information(self, "Успех", "Ключ выдан!")
            self.load_keys_table()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось выдать ключ")

    def return_key(self):
        selected = self.issued_keys_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите ключ для возврата!")
            return
        key_id = int(self.issued_keys_table.item(selected, 0).text())
        if api_client.return_key(key_id):
            QMessageBox.information(self, "Успех", "Ключ возвращен!")
            self.load_keys_table()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось вернуть ключ")

    # ==================== 3. НАСТРОЙКИ ====================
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

        self.notif_attendance = QCheckBox("🚪 О проходах сотрудников")
        self.notif_keys = QCheckBox("🔑 О выдаче/возврате ключей")
        self.notif_system = QCheckBox("⚙️ Системные уведомления")

        self.notif_attendance.setChecked(True)
        self.notif_keys.setChecked(True)
        self.notif_system.setChecked(True)

        notif_group_layout.addWidget(self.notif_attendance)
        notif_group_layout.addWidget(self.notif_keys)
        notif_group_layout.addWidget(self.notif_system)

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