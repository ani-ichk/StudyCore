"""Главное окно для охранника - полная интеграция с API"""

from datetime import datetime
import base64

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QGroupBox, QFileDialog, QMessageBox,
    QFrame, QApplication, QTabWidget, QFormLayout, QDialog, QComboBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QColor

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow
from client.ui.modules import MealWidget, SettingsWidget, NotificationsWidget
from client.ui.modules.qrpopup import QRPopup, QRScannerConfig


class SecurityMainWindow(BaseMainWindow):
    """Главное окно охранника"""

    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="security",
                 available_roles=None, email="", phone="", patronymic=""):
        if available_roles is None:
            available_roles = ["security"]
        super().__init__(user_id, user_name, user_surname, current_role,
                        available_roles, email, phone, patronymic)
        self.role_changed.connect(self._switch_role)
        self.scanner = None
        self.selected_user_for_key = None
        self.selected_user_for_return = None
        self.stat_labels = {}
        self.notifications_widget = None
        self._create_pages()

        # Таймер для автоматического обновления статистики
        self.stats_timer = QTimer()
        self.stats_timer.timeout.connect(self._load_attendance_stats)
        self.stats_timer.start(30000)

    def _switch_role(self, new_role: str) -> None:
        print(f"SecurityMainWindow: смена роли на {new_role}")
        self.role_changed.emit(new_role)

    def create_side_menu(self) -> QFrame:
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
            ("Пропускная система", 0),
            ("Ключница", 1),
            ("Питание", 2),
            ("Уведомления", 3),
            ("Настройки", 4),
            ("Мой профиль", 5)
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
        self.pages = {
            0: self._create_attendance_page(),
            1: self._create_keys_page(),
            2: self.create_meal_page(),
            3: self._create_notifications_page(),
            4: self.create_settings_page(),
            5: self.create_profile_page(),
        }
        for widget in self.pages.values():
            self.content_stack.addWidget(widget)

    def create_meal_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        title = QLabel("Питание")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E; font-family: 'Anonymous Pro';")
        layout.addWidget(title)

        meal_widget = MealWidget(self.user_id, self)
        layout.addWidget(meal_widget)
        return page

    def create_settings_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        title = QLabel("Настройки")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E; font-family: 'Anonymous Pro';")
        layout.addWidget(title)

        settings_widget = SettingsWidget(self)
        layout.addWidget(settings_widget)
        return page

    def switch_page(self, index: int) -> None:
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
                self._load_attendance_stats()
                self._load_attendance_history()
            elif index == 1:
                self._load_keys_table()
            elif index == 3 and self.notifications_widget:
                self.notifications_widget.load_notifications()

    # ==================== 1. ПРОПУСКНАЯ СИСТЕМА ====================

    def _create_attendance_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Пропускная система")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        # Статистика
        stats_container = QFrame()
        stats_container.setObjectName("statsContainer")
        self.stats_layout = QHBoxLayout(stats_container)
        self.stats_layout.setSpacing(20)

        self.stat_labels = {}
        stats_data = [
            ("total_users", "Всего пользователей"),
            ("students", "Учеников"),
            ("teachers", "Учителей"),
            ("entered", "Вошли сегодня"),
            ("inside", "Сейчас в школе"),
        ]

        for key, label in stats_data:
            card = self._create_stat_card(key, label, "0")
            self.stats_layout.addWidget(card)

        layout.addWidget(stats_container)

        # Сканер QR-кода
        scanner_group = self._create_scanner_group()
        layout.addWidget(scanner_group)

        # История проходов
        history_title = QLabel("Последние проходы")
        history_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 10px; font-family: 'Anonymous Pro';")
        layout.addWidget(history_title)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Время", "ФИО", "Событие", "Статус"])
        self.history_table.setStyleSheet(self._table_style())
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.history_table.setMinimumHeight(350)
        layout.addWidget(self.history_table)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(150, 35)
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._refresh_attendance_data)
        layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addStretch()

        QTimer.singleShot(100, self._load_attendance_stats)
        QTimer.singleShot(200, self._load_attendance_history)

        return page

    def _create_stat_card(self, key: str, label: str, value: str) -> QFrame:
        """Создание карточки статистики - цвет как у других ролей"""
        card = QFrame()
        card.setObjectName(f"statCard_{key}")
        card.setFixedHeight(100)
        card.setMinimumWidth(160)
        card.setStyleSheet("""
            QFrame {
                background-color: #114F99;
                border-radius: 16px;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.setSpacing(5)

        value_label = QLabel(value)
        value_label.setObjectName(f"statValue_{key}")
        value_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #FFFFFF;")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label_label = QLabel(label)
        label_label.setStyleSheet("font-size: 12px; color: #FFFFFF;")
        label_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card_layout.addWidget(value_label)
        card_layout.addWidget(label_label)

        self.stat_labels[key] = value_label

        return card

    def _create_scanner_group(self) -> QGroupBox:
        scanner_group = QGroupBox("Сканирование QR-кода")
        scanner_group.setStyleSheet(self._group_style())

        scanner_tabs = QTabWidget()
        scanner_tabs.setStyleSheet(self._tab_style())

        # Вкладка сканирования из файла
        file_tab = QWidget()
        file_layout = QVBoxLayout(file_tab)
        file_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        file_layout.setSpacing(20)

        scan_file_btn = QPushButton("Выбрать изображение с QR-кодом")
        scan_file_btn.setStyleSheet(self._button_style("primary"))
        scan_file_btn.setFixedSize(280, 45)
        scan_file_btn.clicked.connect(self._scan_qr_from_file)
        file_layout.addWidget(scan_file_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        file_info = QLabel("Поддерживаемые форматы: PNG, JPG, JPEG, BMP")
        file_info.setStyleSheet("font-size: 12px; color: #6C7A8A;")
        file_layout.addWidget(file_info, alignment=Qt.AlignmentFlag.AlignCenter)

        file_layout.addStretch()
        scanner_tabs.addTab(file_tab, "Загрузить файл")

        # Вкладка сканирования камерой
        camera_tab = QWidget()
        camera_layout = QVBoxLayout(camera_tab)
        camera_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        camera_layout.setSpacing(20)

        camera_btn = QPushButton("Сканировать камерой")
        camera_btn.setStyleSheet(self._button_style("primary"))
        camera_btn.setFixedSize(280, 45)
        camera_btn.clicked.connect(self._scan_qr_with_camera)
        camera_layout.addWidget(camera_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        camera_info = QLabel("Откроется окно камеры. Наведите на QR-код для автоматического сканирования")
        camera_info.setStyleSheet("font-size: 12px; color: #6C7A8A;")
        camera_layout.addWidget(camera_info, alignment=Qt.AlignmentFlag.AlignCenter)

        camera_layout.addStretch()
        scanner_tabs.addTab(camera_tab, "Сканировать камерой")

        scanner_layout = QVBoxLayout(scanner_group)
        scanner_layout.addWidget(scanner_tabs)

        self.status_label = QLabel("Ожидание сканирования...")
        self.status_label.setStyleSheet("font-size: 14px; color: #6C7A8A; padding: 15px; background-color: #F8F9FA; border-radius: 8px; margin-top: 10px;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scanner_layout.addWidget(self.status_label)

        return scanner_group

    def _scan_qr_from_file(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите изображение с QR-кодом", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if not file_path:
            return

        self.status_label.setText("Сканирование изображения...")
        self.status_label.setStyleSheet("font-size: 14px; color: #114F99; padding: 15px; background-color: #E8F0FE; border-radius: 8px;")
        QApplication.processEvents()

        try:
            import cv2
            img = cv2.imread(file_path)
            if img is None:
                QMessageBox.warning(self, "Ошибка", "Не удалось прочитать изображение")
                self._reset_status_label()
                return

            detector = cv2.QRCodeDetector()
            data, _, _ = detector.detectAndDecode(img)

            if data:
                result = api_client.scan_qr(data, "attendance")
                self._process_scan_result(result)
            else:
                self.status_label.setText("QR-код не найден на изображении")
                self.status_label.setStyleSheet("font-size: 14px; color: #721C24; padding: 15px; background-color: #F8D7DA; border-radius: 8px;")
                QTimer.singleShot(3000, self._reset_status_label)
        except ImportError:
            QMessageBox.warning(self, "Ошибка", "Для сканирования QR-кода требуется установка opencv-python")
            self._reset_status_label()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сканировании: {str(e)}")
            self._reset_status_label()

    def _scan_qr_with_camera(self) -> None:
        try:
            config = QRScannerConfig(
                base_url=api_client.base_url,
                scan_path="/qrcode/scan",
                camera_index=0,
                frame_interval_ms=30,
                close_after_result=True,
                api_key=api_client.access_token
            )
            self.scanner = QRPopup(config)
            self.scanner.scanned.connect(self._on_qr_scanned)
            self.scanner.error.connect(self._on_qr_error)
            self.scanner.show()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сканировании: {str(e)}")

    def _on_qr_scanned(self, result: dict) -> None:
        self._process_scan_result(result)

    def _on_qr_error(self, error_msg: str) -> None:
        QMessageBox.warning(self, "Ошибка сканирования", error_msg)
        self._reset_status_label()

    def _process_scan_result(self, result: dict) -> None:
        if result and result.get("success"):
            user = result.get("user", {})
            user_name = f"{user.get('surname', '')} {user.get('name', '')}".strip()

            event_type = result.get("event_type", "IN")
            event_text = "Вход" if event_type == "IN" else "Выход"

            self.status_label.setText(f"ПРОХОД РАЗРЕШЕН\n\nПользователь: {user_name}\nСобытие: {event_text}\nВремя: {datetime.now().strftime('%H:%M:%S')}")
            self.status_label.setStyleSheet("font-size: 14px; color: #155724; padding: 15px; background-color: #D4EDDA; border-radius: 8px;")

            self._load_attendance_stats()
            self._load_attendance_history()

            QTimer.singleShot(5000, self._reset_status_label)
        elif result and result.get("error"):
            error = result.get("error", "Неизвестная ошибка")
            self.status_label.setText(f"ПРОХОД ЗАПРЕЩЕН\n\n{error}")
            self.status_label.setStyleSheet("font-size: 14px; color: #721C24; padding: 15px; background-color: #F8D7DA; border-radius: 8px;")
            QTimer.singleShot(3000, self._reset_status_label)
        else:
            self.status_label.setText("Ошибка подключения к серверу")
            self.status_label.setStyleSheet("font-size: 14px; color: #721C24; padding: 15px; background-color: #F8D7DA; border-radius: 8px;")
            QTimer.singleShot(3000, self._reset_status_label)

    def _reset_status_label(self) -> None:
        self.status_label.setText("Ожидание сканирования...")
        self.status_label.setStyleSheet("font-size: 14px; color: #6C7A8A; padding: 15px; background-color: #F8F9FA; border-radius: 8px;")

    def _load_attendance_stats(self) -> None:
        try:
            users = api_client.get_users()

            total_users = len(users)
            students = [u for u in users if "student" in u.get("roles", [])]
            total_students = len(students)
            teachers = [u for u in users if "teacher" in u.get("roles", [])]
            total_teachers = len(teachers)

            stats = api_client.get_today_attendance_stats()
            entered_today = stats.get('entered', 0)
            currently_inside = stats.get('currently_inside', 0)

            if hasattr(self, 'stat_labels'):
                self.stat_labels['total_users'].setText(str(total_users))
                self.stat_labels['students'].setText(str(total_students))
                self.stat_labels['teachers'].setText(str(total_teachers))
                self.stat_labels['entered'].setText(str(entered_today))
                self.stat_labels['inside'].setText(str(currently_inside))

                QApplication.processEvents()

        except Exception as e:
            print(f"Load attendance stats error: {e}")

    def _load_attendance_history(self) -> None:
        try:
            history = api_client.get_attendance_history(limit=50)

            self.history_table.setRowCount(len(history))
            for i, record in enumerate(history):
                timestamp = record.get("timestamp", "")
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    time_str = dt.strftime("%d.%m.%Y %H:%M:%S")
                except:
                    time_str = timestamp[:19] if len(timestamp) > 19 else timestamp
                self.history_table.setItem(i, 0, QTableWidgetItem(time_str))

                self.history_table.setItem(i, 1, QTableWidgetItem(record.get("user_name", "-")))

                event_name = record.get("event_name", record.get("event_type", "-"))
                event_item = QTableWidgetItem("Вход" if event_name == "IN" else "Выход")
                event_item.setForeground(QColor("#28A745") if event_name == "IN" else QColor("#DC3545"))
                self.history_table.setItem(i, 2, event_item)

                status = record.get("status", "success")
                status_item = QTableWidgetItem("Успешно" if status == "success" else "Ошибка")
                status_item.setForeground(QColor("#28A745") if status == "success" else QColor("#DC3545"))
                self.history_table.setItem(i, 3, status_item)

            self.history_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Load attendance history error: {e}")

    def _refresh_attendance_data(self) -> None:
        self._load_attendance_stats()
        self._load_attendance_history()
        self.status_label.setText("Данные обновлены")
        self.status_label.setStyleSheet("font-size: 14px; color: #155724; padding: 15px; background-color: #D4EDDA; border-radius: 8px;")
        QTimer.singleShot(2000, self._reset_status_label)

    # ==================== 2. КЛЮЧНИЦА ====================

    def _create_keys_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Ключница")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        qr_actions = QGroupBox("Выдача и возврат ключей по QR-коду")
        qr_actions.setStyleSheet(self._group_style())
        qr_layout = QHBoxLayout(qr_actions)
        qr_layout.setSpacing(20)

        scan_issue_btn = QPushButton("Выдать ключ по QR")
        scan_issue_btn.setStyleSheet(self._button_style("primary"))
        scan_issue_btn.setFixedSize(220, 50)
        scan_issue_btn.clicked.connect(self._scan_qr_for_issue)
        qr_layout.addWidget(scan_issue_btn)

        scan_return_btn = QPushButton("Вернуть ключ по QR")
        scan_return_btn.setStyleSheet(self._button_style("success"))
        scan_return_btn.setFixedSize(220, 50)
        scan_return_btn.clicked.connect(self._scan_qr_for_return)
        qr_layout.addWidget(scan_return_btn)

        refresh_btn = QPushButton("Обновить список")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.setFixedSize(160, 50)
        refresh_btn.clicked.connect(self._load_keys_table)
        qr_layout.addWidget(refresh_btn)

        qr_layout.addStretch()
        layout.addWidget(qr_actions)

        info_label = QLabel(
            "Как работать с ключами:\n\n"
            "1. Для ВЫДАЧИ ключа: нажмите 'Выдать ключ по QR' -> отсканируйте QR-код сотрудника/ученика -> выберите ключ\n"
            "2. Для ВОЗВРАТА ключа: нажмите 'Вернуть ключ по QR' -> отсканируйте QR-код -> выберите ключ для возврата"
        )
        info_label.setStyleSheet("font-size: 12px; color: #6C7A8A; background-color: #F8F9FA; padding: 10px; border-radius: 8px;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        available_tab = QWidget()
        available_layout = QVBoxLayout(available_tab)
        self.available_keys_table = QTableWidget()
        self.available_keys_table.setColumnCount(4)
        self.available_keys_table.setHorizontalHeaderLabels(["ID", "Номер", "Помещение", "Статус"])
        self.available_keys_table.setStyleSheet(self._table_style())
        self.available_keys_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.available_keys_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.available_keys_table.setMinimumHeight(300)
        available_layout.addWidget(self.available_keys_table)
        tabs.addTab(available_tab, "Доступные ключи")

        issued_tab = QWidget()
        issued_layout = QVBoxLayout(issued_tab)
        self.issued_keys_table = QTableWidget()
        self.issued_keys_table.setColumnCount(5)
        self.issued_keys_table.setHorizontalHeaderLabels(["ID", "Номер", "Помещение", "Кому выдан", "Дата выдачи"])
        self.issued_keys_table.setStyleSheet(self._table_style())
        self.issued_keys_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.issued_keys_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.issued_keys_table.setMinimumHeight(300)
        issued_layout.addWidget(self.issued_keys_table)
        tabs.addTab(issued_tab, "Выданные ключи")

        layout.addWidget(tabs)
        self._load_keys_table()
        return page

    def _load_keys_table(self) -> None:
        keys = api_client.get_keys()

        available = [k for k in keys if k.get("status") == "available"]
        issued = [k for k in keys if k.get("status") == "issued"]

        self.available_keys_table.setRowCount(len(available))
        for i, key in enumerate(available):
            self.available_keys_table.setItem(i, 0, QTableWidgetItem(str(key.get("id", ""))))
            self.available_keys_table.setItem(i, 1, QTableWidgetItem(key.get("number", "")))
            self.available_keys_table.setItem(i, 2, QTableWidgetItem(key.get("room_number", "-")))
            status_item = QTableWidgetItem("В наличии")
            status_item.setForeground(QColor("#28A745"))
            self.available_keys_table.setItem(i, 3, status_item)

        self.issued_keys_table.setRowCount(len(issued))
        for i, key in enumerate(issued):
            self.issued_keys_table.setItem(i, 0, QTableWidgetItem(str(key.get("id", ""))))
            self.issued_keys_table.setItem(i, 1, QTableWidgetItem(key.get("number", "")))
            self.issued_keys_table.setItem(i, 2, QTableWidgetItem(key.get("room_number", "-")))

            logs = api_client.get_key_history(key.get("id"))
            taken_by = "-"
            taken_date = "-"
            for log in logs:
                if log.get("action_type") == "issue" and log.get("returned_at") is None:
                    taken_by = log.get("user_name", "-")
                    taken_date = log.get("created_at", "")[:16]
                    break

            self.issued_keys_table.setItem(i, 3, QTableWidgetItem(taken_by))
            self.issued_keys_table.setItem(i, 4, QTableWidgetItem(taken_date))

        self.available_keys_table.resizeColumnsToContents()
        self.issued_keys_table.resizeColumnsToContents()

    def _scan_qr_for_issue(self) -> None:
        try:
            config = QRScannerConfig(
                base_url=api_client.base_url,
                scan_path="/qrcode/scan",
                camera_index=0,
                frame_interval_ms=30,
                close_after_result=True,
                api_key=api_client.access_token
            )
            self.scanner = QRPopup(config)
            self.scanner.scanned.connect(self._on_qr_scanned_for_issue)
            self.scanner.error.connect(self._on_qr_error)
            self.scanner.show()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сканировании: {str(e)}")

    def _on_qr_scanned_for_issue(self, result: dict) -> None:
        if result and result.get("success"):
            user = result.get("user", {})
            self.selected_user_for_key = {
                "id": user.get("id"),
                "name": f"{user.get('surname', '')} {user.get('name', '')}",
                "login": user.get("login", "")
            }
            self._show_issue_key_dialog()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось получить данные пользователя")

    def _show_issue_key_dialog(self) -> None:
        if not self.selected_user_for_key:
            return

        keys = api_client.get_keys()
        available_keys = [k for k in keys if k.get("status") == "available"]

        if not available_keys:
            QMessageBox.warning(self, "Ошибка", "Нет доступных ключей для выдачи")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Выдача ключа")
        dialog.setFixedSize(500, 450)
        layout = QVBoxLayout(dialog)

        info_group = QGroupBox("Информация о пользователе")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)
        info_layout.addRow("ФИО:", QLabel(self.selected_user_for_key.get('name', 'Неизвестно')))
        info_layout.addRow("Логин:", QLabel(self.selected_user_for_key.get('login', '-')))
        info_layout.addRow("ID:", QLabel(str(self.selected_user_for_key.get('id', '-'))))
        layout.addWidget(info_group)

        key_group = QGroupBox("Выбор ключа для выдачи")
        key_group.setStyleSheet(self._group_style())
        key_layout = QVBoxLayout(key_group)

        self.key_combo = QComboBox()
        for key in available_keys:
            self.key_combo.addItem(f"{key.get('number')} - {key.get('room_number', '')}", key.get("id"))
        key_layout.addWidget(self.key_combo)
        layout.addWidget(key_group)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setStyleSheet(self._button_style("danger"))
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)

        issue_btn = QPushButton("Выдать ключ")
        issue_btn.setStyleSheet(self._button_style("success"))
        issue_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(issue_btn)

        layout.addLayout(btn_layout)

        if dialog.exec():
            key_id = self.key_combo.currentData()
            if api_client.issue_key(key_id):
                QMessageBox.information(self, "Успех", f"Ключ выдан пользователю {self.selected_user_for_key['name']}")
                self._load_keys_table()
                self.selected_user_for_key = None
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось выдать ключ")

    def _scan_qr_for_return(self) -> None:
        try:
            config = QRScannerConfig(
                base_url=api_client.base_url,
                scan_path="/qrcode/scan",
                camera_index=0,
                frame_interval_ms=30,
                close_after_result=True,
                api_key=api_client.access_token
            )
            self.scanner = QRPopup(config)
            self.scanner.scanned.connect(self._on_qr_scanned_for_return)
            self.scanner.error.connect(self._on_qr_error)
            self.scanner.show()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сканировании: {str(e)}")

    def _on_qr_scanned_for_return(self, result: dict) -> None:
        if result and result.get("success"):
            user = result.get("user", {})
            self.selected_user_for_return = {
                "id": user.get("id"),
                "name": f"{user.get('surname', '')} {user.get('name', '')}",
                "login": user.get("login", "")
            }
            self._show_return_key_dialog()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось получить данные пользователя")

    def _show_return_key_dialog(self) -> None:
        if not self.selected_user_for_return:
            return

        keys = api_client.get_keys()
        issued_keys = []
        for key in keys:
            if key.get("status") == "issued":
                logs = api_client.get_key_history(key.get("id"))
                for log in logs:
                    if (log.get("action_type") == "issue" and
                        log.get("returned_at") is None and
                        log.get("user_id") == self.selected_user_for_return["id"]):
                        issued_keys.append(key)
                        break

        if not issued_keys:
            QMessageBox.warning(self, "Ошибка", f"У пользователя нет выданных ключей")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Возврат ключа")
        dialog.setFixedSize(500, 450)
        layout = QVBoxLayout(dialog)

        info_group = QGroupBox("Информация о пользователе")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)
        info_layout.addRow("ФИО:", QLabel(self.selected_user_for_return.get('name', 'Неизвестно')))
        info_layout.addRow("Логин:", QLabel(self.selected_user_for_return.get('login', '-')))
        info_layout.addRow("ID:", QLabel(str(self.selected_user_for_return.get('id', '-'))))
        layout.addWidget(info_group)

        key_group = QGroupBox("Ключи на руках у пользователя")
        key_group.setStyleSheet(self._group_style())
        key_layout = QVBoxLayout(key_group)

        self.return_key_combo = QComboBox()
        for key in issued_keys:
            self.return_key_combo.addItem(f"{key.get('number')} - {key.get('room_number', '')}", key.get("id"))
        key_layout.addWidget(self.return_key_combo)
        layout.addWidget(key_group)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setStyleSheet(self._button_style("danger"))
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)

        return_btn = QPushButton("Вернуть ключ")
        return_btn.setStyleSheet(self._button_style("success"))
        return_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(return_btn)

        layout.addLayout(btn_layout)

        if dialog.exec():
            key_id = self.return_key_combo.currentData()
            if api_client.return_key(key_id):
                QMessageBox.information(self, "Успех", f"Ключ возвращен от пользователя {self.selected_user_for_return['name']}")
                self._load_keys_table()
                self.selected_user_for_return = None
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось вернуть ключ")

    # ==================== 3. УВЕДОМЛЕНИЯ ====================

    def _create_notifications_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Уведомления")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        self.notifications_widget = NotificationsWidget(self.user_id, self)
        layout.addWidget(self.notifications_widget)

        QTimer.singleShot(100, lambda: self.notifications_widget.load_notifications())

        return page

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

    def _button_style(self, level: str = "primary") -> str:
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
            "danger": """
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

    def _group_style(self) -> str:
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

    def _tab_style(self) -> str:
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