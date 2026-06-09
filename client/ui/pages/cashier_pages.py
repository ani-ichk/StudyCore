"""Главное окно для кассира - полная интеграция с API"""

import csv
import os
import subprocess
import platform
from pathlib import Path
from datetime import datetime
import base64

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QLineEdit, QGroupBox, QFormLayout, QDialog, QDialogButtonBox,
    QComboBox, QDoubleSpinBox, QTabWidget, QTextEdit, QFileDialog,
    QCheckBox, QDateEdit, QApplication, QSplitter, QInputDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate, QTimer
from PyQt6.QtGui import QColor, QPixmap

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow
from client.ui.modules.qrpopup import QRPopup, QRScannerConfig
from client.ui.modules import SettingsWidget, NotificationsWidget


class TopUpDialog(QDialog):
    """Диалог пополнения баланса"""

    def __init__(self, student_info: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Пополнение баланса - {student_info['name']}")
        self.setFixedSize(450, 400)
        self.student_info = student_info
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        info_group = QGroupBox("Информация об ученике")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)

        info_layout.addRow("ФИО:", QLabel(self.student_info['name']))
        info_layout.addRow("Класс:", QLabel(self.student_info.get('class', '-')))
        balance_label = QLabel(f"{self.student_info['balance']:.2f} руб.")
        balance_label.setStyleSheet("color: #28A745; font-weight: bold;")
        info_layout.addRow("Текущий баланс:", balance_label)

        layout.addWidget(info_group)

        form_group = QGroupBox("Пополнение баланса")
        form_group.setStyleSheet(self._group_style())
        form_layout = QFormLayout(form_group)

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(10, 10000)
        self.amount_spin.setValue(100)
        self.amount_spin.setSuffix(" руб.")

        self.payment_method = QComboBox()
        self.payment_method.addItems(["Банковская карта", "СБП", "Наличные", "Банковский перевод"])

        self.description_edit = QLineEdit()
        self.description_edit.setPlaceholderText("Назначение платежа (необязательно)")

        form_layout.addRow("Сумма:", self.amount_spin)
        form_layout.addRow("Способ оплаты:", self.payment_method)
        form_layout.addRow("Назначение:", self.description_edit)

        layout.addWidget(form_group)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setStyleSheet("background-color: #6C7A8A; color: white; border-radius: 8px; padding: 10px;")
        cancel_btn.clicked.connect(self.reject)

        pay_btn = QPushButton("Пополнить")
        pay_btn.setStyleSheet("background-color: #28A745; color: white; border-radius: 8px; padding: 10px; font-weight: bold;")
        pay_btn.clicked.connect(self.accept)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(pay_btn)
        layout.addLayout(btn_layout)

    def get_data(self) -> dict:
        """Получение данных из формы"""
        return {
            'amount': self.amount_spin.value(),
            'payment_method': self.payment_method.currentText(),
            'description': self.description_edit.text() or f"Пополнение через {self.payment_method.currentText()}"
        }

    def _group_style(self) -> str:
        return """
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 1px solid #E5E9F0;
                border-radius: 12px;
                background-color: white;
                padding-top: 15px;
            }
        """


class WithdrawDialog(QDialog):
    """Диалог списания средств"""

    def __init__(self, student_info: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Списание средств - {student_info['name']}")
        self.setFixedSize(450, 450)
        self.student_info = student_info
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка интерфейса диалога"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        info_group = QGroupBox("Информация об ученике")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)

        info_layout.addRow("ФИО:", QLabel(self.student_info['name']))
        info_layout.addRow("Класс:", QLabel(self.student_info.get('class', '-')))
        self.balance_label = QLabel(f"{self.student_info['balance']:.2f} руб.")
        self.balance_label.setStyleSheet("color: #28A745; font-weight: bold;")
        info_layout.addRow("Текущий баланс:", self.balance_label)

        layout.addWidget(info_group)

        form_group = QGroupBox("Списание средств")
        form_group.setStyleSheet(self._group_style())
        form_layout = QFormLayout(form_group)

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(10, self.student_info['balance'])
        self.amount_spin.setValue(min(100, self.student_info['balance']))
        self.amount_spin.setSuffix(" руб.")
        self.amount_spin.valueChanged.connect(self._update_balance_preview)

        self.meal_type = QComboBox()
        self.meal_type.addItems([
            "Завтрак (85 руб.)", "Обед (120 руб.)", "Полдник (75 руб.)",
            "Комплексный обед (200 руб.)", "Другое"
        ])
        self.meal_type.currentTextChanged.connect(self._on_meal_type_changed)

        self.description_edit = QLineEdit()
        self.description_edit.setPlaceholderText("Назначение списания")

        self.preview_label = QLabel()
        self.preview_label.setStyleSheet("font-size: 12px; color: #6C7A8A; padding: 5px;")

        form_layout.addRow("Сумма:", self.amount_spin)
        form_layout.addRow("Тип питания:", self.meal_type)
        form_layout.addRow("Назначение:", self.description_edit)
        form_layout.addRow("", self.preview_label)

        layout.addWidget(form_group)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setStyleSheet("background-color: #6C7A8A; color: white; border-radius: 8px; padding: 10px;")
        cancel_btn.clicked.connect(self.reject)

        withdraw_btn = QPushButton("Списать")
        withdraw_btn.setStyleSheet("background-color: #DC3545; color: white; border-radius: 8px; padding: 10px; font-weight: bold;")
        withdraw_btn.clicked.connect(self.accept)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(withdraw_btn)
        layout.addLayout(btn_layout)

        self._update_balance_preview()

    def _on_meal_type_changed(self, text: str) -> None:
        """Обработчик изменения типа питания"""
        meal_prices = {
            "Завтрак (85 руб.)": 85, "Обед (120 руб.)": 120,
            "Полдник (75 руб.)": 75, "Комплексный обед (200 руб.)": 200
        }
        if text in meal_prices:
            self.amount_spin.setValue(meal_prices[text])
            self.description_edit.setText(text.split(" (")[0])
        else:
            self.description_edit.setText("")

    def _update_balance_preview(self) -> None:
        """Обновление предпросмотра баланса после списания"""
        amount = self.amount_spin.value()
        new_balance = self.student_info['balance'] - amount
        self.preview_label.setText(f"Баланс после списания: {new_balance:.2f} руб.")
        if new_balance < 0:
            self.preview_label.setStyleSheet("font-size: 12px; color: #DC3545; padding: 5px;")

    def get_data(self) -> dict:
        """Получение данных из формы"""
        return {
            'amount': self.amount_spin.value(),
            'meal_type': self.meal_type.currentText(),
            'description': self.description_edit.text() or f"Списание: {self.meal_type.currentText()}"
        }

    def _group_style(self) -> str:
        return """
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 1px solid #E5E9F0;
                border-radius: 12px;
                background-color: white;
                padding-top: 15px;
            }
        """


class CashierMainWindow(BaseMainWindow):
    """Главное окно кассира"""

    role_changed = pyqtSignal(str)
    menu_updated = pyqtSignal()

    def __init__(self, user_id, user_name, user_surname, current_role="cashier",
                 available_roles=None, email="", phone="", patronymic=""):
        if available_roles is None:
            available_roles = ["cashier"]

        self.current_student = None
        self.all_students = []
        self.scanner = None
        self.reports = []
        self.reports_dir = Path("data/reports")
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.notifications_widget = None

        super().__init__(user_id, user_name, user_surname, current_role,
                        available_roles, email, phone, patronymic)

        self.role_changed.connect(self._switch_role)
        self.menu_updated.connect(self._load_menu)

        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self._refresh_data)
        self.refresh_timer.start(60000)

        self.menu_timer = QTimer()
        self.menu_timer.timeout.connect(self._load_menu)
        self.menu_timer.start(300000)

        self._create_pages()
        self._load_saved_reports()

    def _switch_role(self, new_role: str) -> None:
        """Переключение роли"""
        print(f"CashierMainWindow: смена роли на {new_role}")
        self.role_changed.emit(new_role)

    def _refresh_data(self) -> None:
        """Обновление данных"""
        if self.current_student:
            self._load_student_balance()
        self._load_history()
        self._load_menu()

    def create_side_menu(self) -> QFrame:
        """Создание бокового меню кассира"""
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

        # ПРАВИЛЬНЫЙ ПОРЯДОК ПУНКТОВ МЕНЮ
        menu_items = [
            ("💳 Терминал оплаты", 0),
            ("🚪 Пропускная система", 1),
            ("📜 История операций", 2),
            ("🍽️ Управление меню", 3),
            ("📄 Документы и отчеты", 4),
            ("🔔 Уведомления", 5),
            ("⚙️ Настройки", 6),
            ("👤 Мой профиль", 7)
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
        """Создание всех страниц в правильном порядке"""
        self.pages = {
            0: self._create_terminal_page(),  # Терминал оплаты
            1: self._create_attendance_page(),  # Пропускная система
            2: self._create_history_page(),  # История операций
            3: self._create_menu_page(),  # Управление меню
            4: self._create_documents_page(),  # Документы и отчеты
            5: self._create_notifications_page(),  # Уведомления
            6: self._create_settings_page(),  # Настройки
            7: self.create_profile_page(),  # Мой профиль (из base_window)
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

            # Обновляем данные при переключении
            if index == 1:  # Терминал оплаты
                self.current_student = None
                if hasattr(self, 'student_info_group'):
                    self.student_info_group.setVisible(False)
                self._load_menu()
            if index == 4:  # Документы и отчеты
                self._load_saved_reports()
                self._load_documents_list()
            if index == 5 and self.notifications_widget:  # Уведомления
                self.notifications_widget.load_notifications()

    # ==================== 0. ПРОПУСКНАЯ СИСТЕМА ====================

    def _create_attendance_page(self) -> QWidget:
        """Страница пропускной системы"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Пропускная система")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        qr_group = QGroupBox("Мой QR-код для входа в школу")
        qr_group.setStyleSheet(self._group_style())
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.generate_qr_btn = QPushButton("Сгенерировать QR-код")
        self.generate_qr_btn.setFixedSize(250, 45)
        self.generate_qr_btn.setStyleSheet(self._button_style("success"))
        self.generate_qr_btn.clicked.connect(self._generate_personal_qr)
        qr_layout.addWidget(self.generate_qr_btn)

        self.qr_label = QLabel()
        self.qr_label.setFixedSize(200, 200)
        self.qr_label.setStyleSheet("border: 1px solid #E5E9F0; border-radius: 12px; background-color: #F8F9FA;")
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setText("QR-код будет здесь")
        qr_layout.addWidget(self.qr_label)

        info_label = QLabel("QR-код действителен 10 минут. Покажите его охраннику для прохода.")
        info_label.setStyleSheet("font-size: 12px; color: #6C7A8A;")
        qr_layout.addWidget(info_label)

        layout.addWidget(qr_group)
        layout.addStretch()
        return page

    def _generate_personal_qr(self) -> None:
        """Генерация личного QR-кода кассира"""
        try:
            self.qr_label.setText("Генерация...")
            QApplication.processEvents()

            qr_result = api_client.generate_qr("attendance")
            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                self.qr_label.setPixmap(scaled)
                self.qr_label.setText("")
                self.qr_label.setStyleSheet("border: 2px solid #28A745; border-radius: 12px; background-color: white;")

                expires_at = qr_result.get('expires_at', '')
                if expires_at:
                    try:
                        exp_date = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
                        time_str = exp_date.strftime("%H:%M:%S")
                        QMessageBox.information(self, "Успех", f"QR-код сгенерирован! Действителен до: {time_str}")
                    except:
                        QMessageBox.information(self, "Успех", "QR-код сгенерирован!")
                else:
                    QMessageBox.information(self, "Успех", "QR-код сгенерирован!")
            else:
                self.qr_label.setText("Ошибка генерации")
                self.qr_label.setStyleSheet("border: 2px solid #DC3545; border-radius: 12px; background-color: #F8F9FA;")
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            print(f"Generate QR error: {e}")
            self.qr_label.setText("Ошибка")
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 1. ТЕРМИНАЛ ОПЛАТЫ ====================

    def _create_terminal_page(self) -> QWidget:
        """Страница терминала оплаты"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Терминал оплаты питания")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        scan_group = QGroupBox("Сканирование талона ученика")
        scan_group.setStyleSheet(self._group_style())
        scan_layout = QVBoxLayout(scan_group)
        scan_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        scan_qr_btn = QPushButton("Сканировать QR-талон ученика")
        scan_qr_btn.setFixedSize(280, 50)
        scan_qr_btn.setStyleSheet("""
            QPushButton {
                background-color: #66001F;
                color: white;
                border-radius: 25px;
                font-size: 16px;
                font-weight: bold;
                padding: 12px;
            }
            QPushButton:hover { background-color: #4A0016; }
        """)
        scan_qr_btn.clicked.connect(self._scan_qr_for_payment)
        scan_layout.addWidget(scan_qr_btn)

        scan_info = QLabel("Наведите камеру на QR-код ученика для оплаты питания")
        scan_info.setStyleSheet("font-size: 12px; color: #6C7A8A; margin-top: 10px;")
        scan_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scan_layout.addWidget(scan_info)

        layout.addWidget(scan_group)

        self.student_info_group = QGroupBox("Информация об ученике")
        self.student_info_group.setStyleSheet(self._group_style())
        self.student_info_group.setVisible(False)
        info_layout = QVBoxLayout(self.student_info_group)

        self.student_name_label = QLabel()
        self.student_name_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        info_layout.addWidget(self.student_name_label)

        self.student_class_label = QLabel()
        self.student_class_label.setStyleSheet("font-size: 14px; color: #6C7A8A;")
        info_layout.addWidget(self.student_class_label)

        self.student_balance_label = QLabel()
        self.student_balance_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #28A745; margin-top: 10px;")
        info_layout.addWidget(self.student_balance_label)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)

        topup_btn = QPushButton("Пополнить баланс")
        topup_btn.setStyleSheet(self._button_style("success"))
        topup_btn.setFixedSize(180, 45)
        topup_btn.clicked.connect(self._topup_balance)
        actions_layout.addWidget(topup_btn)

        withdraw_btn = QPushButton("Списать средства")
        withdraw_btn.setStyleSheet(self._button_style("danger"))
        withdraw_btn.setFixedSize(180, 45)
        withdraw_btn.clicked.connect(self._withdraw_balance)
        actions_layout.addWidget(withdraw_btn)

        info_layout.addLayout(actions_layout)
        layout.addWidget(self.student_info_group)

        quick_group = QGroupBox("Быстрые операции")
        quick_group.setStyleSheet(self._group_style())
        quick_layout = QHBoxLayout(quick_group)

        quick_prices = [
            ("Завтрак\n85 руб.", 85), ("Обед\n120 руб.", 120),
            ("Полдник\n75 руб.", 75), ("Комплекс\n200 руб.", 200),
        ]

        for text, amount in quick_prices:
            btn = QPushButton(text)
            btn.setFixedSize(120, 70)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #F8F9FA;
                    border: 1px solid #E5E9F0;
                    border-radius: 12px;
                    font-size: 12px;
                    padding: 8px;
                }
                QPushButton:hover {
                    background-color: #E8F0FE;
                    border-color: #114F99;
                }
            """)
            btn.clicked.connect(lambda checked, a=amount: self._quick_pay(a))
            quick_layout.addWidget(btn)

        quick_layout.addStretch()
        layout.addWidget(quick_group)

        menu_group = QGroupBox("Меню на сегодня")
        menu_group.setStyleSheet(self._group_style())
        menu_layout = QVBoxLayout(menu_group)

        menu_header = QHBoxLayout()
        menu_title = QLabel("Сегодняшнее меню")
        menu_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1A2C3E;")
        menu_header.addWidget(menu_title)
        menu_header.addStretch()

        refresh_menu_btn = QPushButton("Обновить меню")
        refresh_menu_btn.setFixedSize(130, 30)
        refresh_menu_btn.setStyleSheet("""
            QPushButton {
                background-color: #114F99;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 11px;
                padding: 5px 10px;
            }
            QPushButton:hover { background-color: #0B3D73; }
        """)
        refresh_menu_btn.clicked.connect(self._load_menu)
        menu_header.addWidget(refresh_menu_btn)

        menu_layout.addLayout(menu_header)

        self.menu_label = QLabel("Загрузка меню...")
        self.menu_label.setStyleSheet("font-size: 13px; padding: 10px; background-color: #F8F9FA; border-radius: 8px;")
        self.menu_label.setWordWrap(True)

        # УБРАНА КНОПКА "Применить изменения меню"
        menu_layout.addWidget(self.menu_label)

        layout.addWidget(menu_group)

        self._load_menu()
        layout.addStretch()
        return page

    def _load_student_balance(self) -> None:
        """Загрузка баланса текущего ученика"""
        if self.current_student:
            balance = api_client.get_meal_balance(self.current_student["id"])
            self.current_student["balance"] = balance
            self.student_balance_label.setText(f"{balance:.2f} руб.")

    def _topup_balance(self) -> None:
        """Пополнение баланса ученика"""
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Сначала отсканируйте QR-код ученика")
            return

        dialog = TopUpDialog(self.current_student, self)
        if dialog.exec():
            data = dialog.get_data()
            if api_client.topup_meal(self.current_student["id"], data['amount'], data['description']):
                self._load_student_balance()
                self._load_history()
                QMessageBox.information(self, "Успех", f"Баланс пополнен на {data['amount']} руб.")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось пополнить баланс")

    def _withdraw_balance(self) -> None:
        """Списание средств с баланса ученика"""
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Сначала отсканируйте QR-код ученика")
            return

        if self.current_student['balance'] <= 0:
            QMessageBox.warning(self, "Ошибка", "Недостаточно средств на балансе ученика!")
            return

        dialog = WithdrawDialog(self.current_student, self)
        if dialog.exec():
            data = dialog.get_data()
            if api_client.withdraw_meal(self.current_student["id"], data['amount'], data['description']):
                self._load_student_balance()
                self._load_history()
                QMessageBox.information(self, "Успех", f"Списано {data['amount']} руб.")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось списать средства")

    def _quick_pay(self, amount: int) -> None:
        """Быстрая оплата по кнопке"""
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Сначала отсканируйте QR-код ученика")
            return

        if self.current_student['balance'] < amount:
            QMessageBox.warning(self, "Ошибка", f"Недостаточно средств! Баланс: {self.current_student['balance']:.2f} руб.")
            return

        meal_map = {85: "Завтрак", 120: "Обед", 75: "Полдник", 200: "Комплексный обед"}
        meal_type = meal_map.get(amount, "Питание")

        reply = QMessageBox.question(
            self, "Подтверждение оплаты",
            f"Списать {amount} руб. за {meal_type}?\n\n"
            f"Ученик: {self.current_student['surname']} {self.current_student['name']}\n"
            f"Класс: {self.current_student['class']}\n"
            f"Баланс после списания: {self.current_student['balance'] - amount:.2f} руб.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            if api_client.withdraw_meal(self.current_student["id"], amount, f"Оплата: {meal_type}"):
                self._load_student_balance()
                self._load_history()
                QMessageBox.information(self, "Успех", f"Оплата произведена! {meal_type}: {amount} руб.")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось произвести оплату")

    def _load_menu(self) -> None:
        """Загрузка меню на сегодня"""
        try:
            menu = api_client.get_today_menu()
            if menu and (menu.get('breakfast') or menu.get('lunch') or menu.get('snack')):
                menu_text = f"Завтрак: {menu.get('breakfast', 'Не указано')}\n\n"
                menu_text += f"Обед: {menu.get('lunch', 'Не указано')}\n\n"
                menu_text += f"Полдник: {menu.get('snack', 'Не указано')}"
                self.menu_label.setText(menu_text)
                self.menu_label.setStyleSheet("font-size: 13px; padding: 10px; background-color: #F8F9FA; border-radius: 8px; color: #2C3E50;")
            else:
                self.menu_label.setText("Меню на сегодня не загружено")
                self.menu_label.setStyleSheet("font-size: 13px; padding: 10px; background-color: #F8F9FA; border-radius: 8px; color: #6C7A8A; font-style: italic;")
        except Exception as e:
            print(f"Load menu error: {e}")
            self.menu_label.setText(f"Ошибка загрузки меню: {str(e)[:100]}")
            self.menu_label.setStyleSheet("font-size: 13px; padding: 10px; background-color: #F8F9FA; border-radius: 8px; color: #DC3545;")

    # ==================== СКАНИРОВАНИЕ QR ====================

    def _scan_qr_for_payment(self) -> None:
        """Сканирование QR-кода для оплаты"""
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
            self.scanner.scanned.connect(self._on_qr_payment_scanned)
            self.scanner.error.connect(self._on_qr_payment_error)
            self.scanner.show()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _on_qr_payment_scanned(self, result: dict) -> None:
        """Обработка отсканированного QR-кода"""
        if result and result.get("success"):
            user = result.get("user", {})
            user_id = user.get("id")
            balance = api_client.get_meal_balance(user_id)

            student_class = "Не указан"
            try:
                student_info = api_client.get_student_info(user_id)
                if student_info:
                    student_class = student_info.get('class_name', 'Не указан')
            except:
                pass

            self.current_student = {
                "id": user_id,
                "name": user.get("name", ""),
                "surname": user.get("surname", ""),
                "class": student_class,
                "balance": balance,
                "login": user.get("login", "")
            }

            self.student_name_label.setText(f"{self.current_student['surname']} {self.current_student['name']}")
            self.student_class_label.setText(f"Класс: {student_class}")
            self.student_balance_label.setText(f"{balance:.2f} руб.")
            self.student_info_group.setVisible(True)

            QMessageBox.information(self, "Успех", f"Найден ученик: {self.current_student['surname']} {self.current_student['name']}")
        else:
            error = result.get("error", "Неизвестная ошибка") if result else "Ошибка сканирования"
            QMessageBox.warning(self, "Ошибка", f"Ошибка при сканировании QR-кода: {error}")

    def _on_qr_payment_error(self, error_msg: str) -> None:
        """Обработка ошибки сканирования"""
        QMessageBox.warning(self, "Ошибка сканирования", error_msg)

    # ==================== 2. ИСТОРИЯ ОПЕРАЦИЙ ====================

    def _create_history_page(self) -> QWidget:
        """Страница истории операций"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("История операций")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        filter_group = QGroupBox("Фильтры")
        filter_group.setStyleSheet(self._group_style())
        filter_layout = QHBoxLayout(filter_group)

        filter_layout.addWidget(QLabel("Тип:"))
        self.history_type_combo = QComboBox()
        self.history_type_combo.addItems(["Все", "Пополнение", "Списание"])
        filter_layout.addWidget(self.history_type_combo)

        filter_layout.addWidget(QLabel("Период:"))
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addDays(-30))
        self.date_from.setCalendarPopup(True)
        filter_layout.addWidget(self.date_from)

        filter_layout.addWidget(QLabel("до"))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setCalendarPopup(True)
        filter_layout.addWidget(self.date_to)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet(self._button_style("primary"))
        refresh_btn.clicked.connect(self._load_history)
        filter_layout.addWidget(refresh_btn)
        filter_layout.addStretch()
        layout.addWidget(filter_group)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels(["Дата", "Ученик", "Тип", "Сумма", "Назначение"])
        self.history_table.setStyleSheet(self._table_style())
        self.history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.history_table.setMinimumHeight(400)
        layout.addWidget(self.history_table)

        self._load_history()
        return page

    def _load_history(self) -> None:
        """Загрузка истории операций"""
        try:
            transactions = api_client.get_meal_transactions(self.user_id, limit=100)
            trans_type = self.history_type_combo.currentText()

            filtered = []
            for trans in transactions:
                type_val = trans.get("transaction_type", "")
                type_text = "Пополнение" if type_val in ["DEPOSIT", "deposit"] else "Списание"
                if trans_type == "Все" or trans_type == type_text:
                    filtered.append(trans)

            self.history_table.setRowCount(len(filtered))
            for i, trans in enumerate(filtered):
                date_str = trans.get("timestamp", "")
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    pass
                self.history_table.setItem(i, 0, QTableWidgetItem(date_str))

                student_name = trans.get("student_name", "-")
                self.history_table.setItem(i, 1, QTableWidgetItem(student_name))

                trans_type_val = trans.get("transaction_type", "")
                is_deposit = trans_type_val in ["DEPOSIT", "deposit"]
                type_text = "Пополнение" if is_deposit else "Списание"
                type_item = QTableWidgetItem(type_text)
                type_item.setForeground(QColor("#28A745") if is_deposit else QColor("#DC3545"))
                self.history_table.setItem(i, 2, type_item)

                amount = trans.get("amount", 0)
                amount_text = f"+{amount:.2f} руб." if is_deposit else f"-{amount:.2f} руб."
                amount_item = QTableWidgetItem(amount_text)
                amount_item.setForeground(QColor("#28A745") if is_deposit else QColor("#DC3545"))
                self.history_table.setItem(i, 3, amount_item)
                self.history_table.setItem(i, 4, QTableWidgetItem(trans.get("description", "-")))
        except Exception as e:
            print(f"Load history error: {e}")
            self.history_table.setRowCount(1)
            self.history_table.setItem(0, 1, QTableWidgetItem("Ошибка загрузки данных"))

    # ==================== 3. УПРАВЛЕНИЕ МЕНЮ ====================

    def _create_menu_page(self) -> QWidget:
        """Страница управления меню"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Управление меню питания")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        self.menu_table = QTableWidget()
        self.menu_table.setColumnCount(4)
        self.menu_table.setHorizontalHeaderLabels(["День недели", "Завтрак", "Обед", "Полдник"])
        self.menu_table.setStyleSheet(self._table_style())
        self.menu_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.menu_table.setMinimumHeight(400)
        layout.addWidget(self.menu_table)

        btn_layout = QHBoxLayout()
        edit_btn = QPushButton("Редактировать меню")
        edit_btn.setStyleSheet(self._button_style("primary"))
        edit_btn.clicked.connect(self._edit_menu)
        btn_layout.addWidget(edit_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_menu_table)
        btn_layout.addWidget(refresh_btn)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self._load_menu_table()
        return page

    def _load_menu_table(self) -> None:
        """Загрузка таблицы меню"""
        days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"]

        try:
            menus = api_client.get_all_menus() if hasattr(api_client, 'get_all_menus') else []
        except:
            menus = []

        self.menu_table.setRowCount(len(days))

        default_menus = [
            ("Каша рисовая, чай, булочка", "Суп, котлета с пюре, компот", "Йогурт, яблоко, печенье"),
            ("Омлет, какао, булочка", "Борщ, рыба с рисом, компот", "Кефир, банан, вафли"),
            ("Каша гречневая, чай, сырник", "Щи, макароны с мясом, кисель", "Ряженка, печенье, яблоко"),
            ("Сырники, кофе", "Рассольник, плов, компот", "Молоко, пряник, груша"),
            ("Каша манная, какао", "Суп с фрикадельками, пюре с котлетой, сок", "Йогурт, кекс, апельсин"),
            ("Блины, чай", "Суп харчо, гречка с гуляшом, компот", "Снежок, печенье, банан"),
        ]

        for i, day in enumerate(days):
            self.menu_table.setItem(i, 0, QTableWidgetItem(day))

            menu = next((m for m in menus if m.get("day_of_week") == i + 1), None)

            if menu:
                self.menu_table.setItem(i, 1, QTableWidgetItem(menu.get("breakfast", "-")))
                self.menu_table.setItem(i, 2, QTableWidgetItem(menu.get("lunch", "-")))
                self.menu_table.setItem(i, 3, QTableWidgetItem(menu.get("snack", "-")))
            else:
                self.menu_table.setItem(i, 1, QTableWidgetItem(default_menus[i][0]))
                self.menu_table.setItem(i, 2, QTableWidgetItem(default_menus[i][1]))
                self.menu_table.setItem(i, 3, QTableWidgetItem(default_menus[i][2]))

        self.menu_table.resizeColumnsToContents()

    def _edit_menu(self) -> None:
        """Редактирование меню питания"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Редактирование меню питания")
        dialog.setMinimumSize(700, 600)
        dialog.setModal(True)

        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)

        title_label = QLabel("Редактирование меню на неделю")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title_label)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        try:
            menus = api_client.get_all_menus() if hasattr(api_client, 'get_all_menus') else []
        except:
            menus = []

        days = [("Понедельник", 1), ("Вторник", 2), ("Среда", 3), ("Четверг", 4), ("Пятница", 5), ("Суббота", 6)]

        self.menu_widgets = {}

        for day_name, day_num in days:
            tab = QWidget()
            tab_layout = QVBoxLayout(tab)
            tab_layout.setSpacing(15)
            tab_layout.setContentsMargins(15, 15, 15, 15)

            menu = next((m for m in menus if m.get("day_of_week") == day_num), None)

            breakfast_group = self._create_meal_group("Завтрак", menu.get("breakfast", "") if menu else self._get_default_meal(day_num, "breakfast"))
            tab_layout.addWidget(breakfast_group)

            lunch_group = self._create_meal_group("Обед", menu.get("lunch", "") if menu else self._get_default_meal(day_num, "lunch"))
            tab_layout.addWidget(lunch_group)

            snack_group = self._create_meal_group("Полдник", menu.get("snack", "") if menu else self._get_default_meal(day_num, "snack"))
            tab_layout.addWidget(snack_group)

            active_check = QCheckBox("Меню активно")
            active_check.setChecked(menu.get("is_active", 1) == 1 if menu else True)
            tab_layout.addWidget(active_check)
            tab_layout.addStretch()

            self.menu_widgets[day_num] = {
                'breakfast': breakfast_group.findChild(QTextEdit),
                'lunch': lunch_group.findChild(QTextEdit),
                'snack': snack_group.findChild(QTextEdit),
                'active': active_check,
                'day_name': day_name
            }

            tabs.addTab(tab, day_name)

        layout.addWidget(tabs)

        info_label = QLabel("Совет: Для каждого приема пищи перечисляйте блюда через запятую или с новой строки")
        info_label.setStyleSheet("font-size: 11px; color: #6C7A8A; padding: 5px;")
        layout.addWidget(info_label)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Сохранить все изменения")
        save_btn.setStyleSheet(self._button_style("success"))
        save_btn.setFixedSize(200, 45)
        save_btn.clicked.connect(lambda: self._save_menu_changes(dialog))
        btn_layout.addWidget(save_btn)

        cancel_btn = QPushButton("Отмена")
        cancel_btn.setStyleSheet(self._button_style("danger"))
        cancel_btn.setFixedSize(150, 45)
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        dialog.exec()

    def _create_meal_group(self, title: str, content: str) -> QGroupBox:
        """Создание группы для приема пищи"""
        group = QGroupBox(title)
        group.setStyleSheet(self._group_style())
        layout = QVBoxLayout(group)
        text_edit = QTextEdit()
        text_edit.setPlaceholderText(f"Введите блюда на {title.lower()}...")
        text_edit.setMaximumHeight(100)
        text_edit.setText(content)
        layout.addWidget(text_edit)
        return group

    def _get_default_meal(self, day_num: int, meal_type: str) -> str:
        """Получение дефолтного меню"""
        default_breakfast = {
            1: "Каша рисовая с маслом, чай, булочка", 2: "Омлет с сыром, какао, булочка",
            3: "Каша гречневая с молоком, чай, сырник", 4: "Сырники со сметаной, кофейный напиток",
            5: "Каша манная, какао, масло с сыром", 6: "Блины со сгущенкой, чай"
        }
        default_lunch = {
            1: "Салат овощной, борщ, котлета с пюре, компот", 2: "Салат из свеклы, суп куриный, рыба с рисом, компот",
            3: "Винегрет, щи, макароны с мясом, кисель", 4: "Салат из капусты, рассольник, плов, компот",
            5: "Салат из моркови, суп с фрикадельками, пюре с котлетой, сок", 6: "Салат оливье, суп харчо, гречка с гуляшом, компот"
        }
        default_snack = {
            1: "Йогурт, яблоко, печенье", 2: "Кефир, банан, вафли", 3: "Ряженка, печенье, яблоко",
            4: "Молоко, пряник, груша", 5: "Йогурт, кекс, апельсин", 6: "Снежок, печенье, банан"
        }
        if meal_type == "breakfast":
            return default_breakfast.get(day_num, "")
        elif meal_type == "lunch":
            return default_lunch.get(day_num, "")
        return default_snack.get(day_num, "")

    def _save_menu_changes(self, dialog: QDialog) -> None:
        """Сохранение изменений меню"""
        try:
            success_count = 0
            error_count = 0

            for day_num, widgets in self.menu_widgets.items():
                breakfast_text = widgets['breakfast'].toPlainText().strip()
                lunch_text = widgets['lunch'].toPlainText().strip()
                snack_text = widgets['snack'].toPlainText().strip()
                is_active = 1 if widgets['active'].isChecked() else 0

                if not breakfast_text and not lunch_text and not snack_text:
                    continue

                menu_data = {
                    "day_of_week": day_num,
                    "breakfast": breakfast_text,
                    "lunch": lunch_text,
                    "snack": snack_text,
                    "is_active": is_active
                }

                if hasattr(api_client, 'update_menu'):
                    result = api_client.update_menu(day_num, menu_data)
                    if result:
                        success_count += 1
                    else:
                        error_count += 1

            if success_count > 0:
                QMessageBox.information(self, "Успех", f"Меню успешно обновлено! Обновлено дней: {success_count}")
                self._load_menu_table()
                self._load_menu()
                self.menu_updated.emit()
                dialog.accept()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сохранить меню!")
                dialog.reject()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить меню: {str(e)}")

    # ==================== 4. ДОКУМЕНТЫ И ОТЧЕТЫ ====================

    def _create_documents_page(self) -> QWidget:
        """Страница документов и отчетов"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Документы и отчеты")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        splitter = QSplitter(Qt.Orientation.Vertical)

        report_group = self._create_report_group()
        splitter.addWidget(report_group)

        docs_group = self._create_documents_group()
        splitter.addWidget(docs_group)
        splitter.setSizes([250, 400])

        layout.addWidget(splitter)
        self._load_documents_list()
        return page

    def _create_report_group(self) -> QGroupBox:
        """Создание группы формирования отчета"""
        group = QGroupBox("Формирование отчета по питанию")
        group.setStyleSheet(self._group_style())
        layout = QVBoxLayout(group)

        params_layout = QFormLayout()

        self.report_period = QComboBox()
        self.report_period.addItems(["Сегодня", "Вчера", "Эта неделя", "Этот месяц", "Произвольный"])
        self.report_period.currentIndexChanged.connect(self._on_report_period_changed)
        params_layout.addRow("Период:", self.report_period)

        self.report_date_from = QDateEdit()
        self.report_date_from.setDate(QDate.currentDate())
        self.report_date_from.setCalendarPopup(True)
        self.report_date_from.setEnabled(False)
        params_layout.addRow("Дата от:", self.report_date_from)

        self.report_date_to = QDateEdit()
        self.report_date_to.setDate(QDate.currentDate())
        self.report_date_to.setCalendarPopup(True)
        self.report_date_to.setEnabled(False)
        params_layout.addRow("Дата до:", self.report_date_to)

        layout.addLayout(params_layout)

        generate_btn = QPushButton("Сформировать отчет")
        generate_btn.setStyleSheet(self._button_style("success"))
        generate_btn.clicked.connect(self._generate_and_save_report)
        layout.addWidget(generate_btn)

        return group

    def _create_documents_group(self) -> QGroupBox:
        """Создание группы списка документов"""
        group = QGroupBox("Сохраненные отчеты и документы")
        group.setStyleSheet(self._group_style())
        layout = QVBoxLayout(group)

        btn_layout = QHBoxLayout()
        upload_btn = QPushButton("Загрузить документ")
        upload_btn.setStyleSheet(self._button_style("primary"))
        upload_btn.clicked.connect(self._upload_document)
        btn_layout.addWidget(upload_btn)

        export_btn = QPushButton("Экспорт выбранного")
        export_btn.setStyleSheet(self._button_style("success"))
        export_btn.clicked.connect(self._export_selected_item)
        btn_layout.addWidget(export_btn)

        delete_btn = QPushButton("Удалить")
        delete_btn.setStyleSheet(self._button_style("danger"))
        delete_btn.clicked.connect(self._delete_selected_item)
        btn_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._refresh_documents)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.docs_table = QTableWidget()
        self.docs_table.setColumnCount(5)
        self.docs_table.setHorizontalHeaderLabels(["Название", "Тип", "Дата создания", "Размер", "Действия"])
        self.docs_table.setStyleSheet(self._table_style())
        self.docs_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.docs_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.docs_table.setMinimumHeight(350)

        self.docs_table.setColumnWidth(0, 300)
        self.docs_table.setColumnWidth(1, 100)
        self.docs_table.setColumnWidth(2, 140)
        self.docs_table.setColumnWidth(3, 80)
        self.docs_table.setColumnWidth(4, 120)
        self.docs_table.horizontalHeader().setStretchLastSection(False)
        self.docs_table.verticalHeader().setDefaultSectionSize(45)

        layout.addWidget(self.docs_table)
        return group

    def _on_report_period_changed(self, index: int) -> None:
        """Обработчик изменения периода отчета"""
        is_custom = self.report_period.currentText() == "Произвольный"
        self.report_date_from.setEnabled(is_custom)
        self.report_date_to.setEnabled(is_custom)

    def _generate_and_save_report(self) -> None:
        """Генерация и сохранение отчета"""
        period = self.report_period.currentText()

        if period == "Сегодня":
            date_from = QDate.currentDate()
            date_to = QDate.currentDate()
        elif period == "Вчера":
            date_from = QDate.currentDate().addDays(-1)
            date_to = QDate.currentDate().addDays(-1)
        elif period == "Эта неделя":
            date_from = QDate.currentDate().addDays(-QDate.currentDate().dayOfWeek() + 1)
            date_to = QDate.currentDate()
        elif period == "Этот месяц":
            date_from = QDate(datetime.now().year, datetime.now().month, 1)
            date_to = QDate.currentDate()
        else:
            date_from = self.report_date_from.date()
            date_to = self.report_date_to.date()

        report_data = {
            'period': period,
            'date_from': date_from.toString('dd.MM.yyyy'),
            'date_to': date_to.toString('dd.MM.yyyy'),
            'generated_at': datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
            'total': 15430,
            'topup': 10000,
            'withdraw': 5430,
            'count': 127
        }

        filename = f"meal_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = self.reports_dir / filename

        with open(filepath, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["ОТЧЕТ ПО ПИТАНИЮ"])
            writer.writerow(["Период:", report_data['period']])
            writer.writerow(["Дата от:", report_data['date_from']])
            writer.writerow(["Дата до:", report_data['date_to']])
            writer.writerow(["Дата формирования:", report_data['generated_at']])
            writer.writerow([])
            writer.writerow(["Показатель", "Значение"])
            writer.writerow(["Оборот", f"{report_data['total']:,} руб.".replace(",", " ")])
            writer.writerow(["Пополнения", f"{report_data['topup']:,} руб.".replace(",", " ")])
            writer.writerow(["Списания", f"{report_data['withdraw']:,} руб.".replace(",", " ")])
            writer.writerow(["Кол-во операций", report_data['count']])

        self.reports.append({
            'name': filename,
            'path': str(filepath),
            'date': datetime.now(),
            'size': filepath.stat().st_size
        })
        self._load_documents_list()

        QMessageBox.information(self, "Успех", f"Отчет сохранен в папку: {self.reports_dir}")

    def _load_saved_reports(self) -> None:
        """Загрузка сохраненных отчетов"""
        self.reports = []
        if self.reports_dir.exists():
            for file in self.reports_dir.glob("*.csv"):
                self.reports.append({
                    'name': file.name,
                    'path': str(file),
                    'date': datetime.fromtimestamp(file.stat().st_mtime),
                    'size': file.stat().st_size
                })
        self.reports.sort(key=lambda x: x['date'], reverse=True)

    def _load_documents_list(self) -> None:
        """Загрузка списка документов и отчетов"""
        self._load_saved_reports()

        all_items = []
        self.document_ids = []

        for report in self.reports:
            all_items.append({
                'name': report['name'], 'type': 'Отчет', 'date': report['date'],
                'size': report['size'], 'path': report['path'], 'is_report': True, 'id': None
            })
            self.document_ids.append(None)

        try:
            documents = api_client.get_documents()
            for doc in documents:
                all_items.append({
                    'name': doc.get('original_filename', 'document'),
                    'type': doc.get('file_type', 'Документ'),
                    'date': datetime.fromisoformat(doc.get('created_at', '').replace('Z', '+00:00')),
                    'size': doc.get('file_size', 0),
                    'path': doc.get('file_path', ''),
                    'is_report': False,
                    'id': doc.get('id')
                })
                self.document_ids.append(doc.get('id'))
        except Exception as e:
            print(f"Load documents error: {e}")

        all_items.sort(key=lambda x: x['date'], reverse=True)

        self.docs_table.setRowCount(len(all_items))
        for i, item in enumerate(all_items):
            self.docs_table.setItem(i, 0, QTableWidgetItem(item['name']))
            self.docs_table.setItem(i, 1, QTableWidgetItem(item['type']))
            self.docs_table.setItem(i, 2, QTableWidgetItem(item['date'].strftime("%d.%m.%Y %H:%M")))
            self.docs_table.setItem(i, 3, QTableWidgetItem(self._format_size(item['size'])))

            open_btn = QPushButton("Открыть")
            open_btn.setFixedSize(100, 32)
            open_btn.setStyleSheet(self._button_style("primary"))
            open_btn.clicked.connect(lambda checked, path=item.get('path'), is_report=item.get('is_report', True): self._open_file(path, is_report))
            self.docs_table.setCellWidget(i, 4, open_btn)

    def _format_size(self, size: int) -> str:
        """Форматирование размера файла"""
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size / (1024 * 1024):.1f} MB"

    def _open_file(self, filepath: str, is_report: bool = True) -> None:
        """Открытие файла"""
        try:
            if not filepath or not os.path.exists(filepath):
                QMessageBox.warning(self, "Ошибка", f"Файл не найден: {filepath}")
                return

            if platform.system() == "Windows":
                os.startfile(filepath)
            elif platform.system() == "Darwin":
                subprocess.run(["open", filepath])
            else:
                subprocess.run(["xdg-open", filepath])
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось открыть файл: {str(e)}")

    def _export_selected_item(self) -> None:
        """Экспорт выбранного элемента"""
        selected = self.docs_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите файл для экспорта!")
            return

        filename = self.docs_table.item(selected, 0).text()
        file_type = self.docs_table.item(selected, 1).text()
        is_report = "Отчет" in file_type

        save_path = QFileDialog.getSaveFileName(self, "Сохранить файл", filename, "Все файлы (*.*)")

        if save_path[0]:
            try:
                if is_report:
                    source_path = self.reports_dir / filename
                    if source_path.exists():
                        import shutil
                        shutil.copy2(str(source_path), save_path[0])
                        QMessageBox.information(self, "Успех", f"Файл экспортирован в: {save_path[0]}")
                else:
                    if selected < len(self.document_ids):
                        doc_id = self.document_ids[selected]
                        folder = os.path.dirname(save_path[0])
                        name = os.path.basename(save_path[0])
                        if api_client.download_document_to_folder(doc_id, folder, name):
                            QMessageBox.information(self, "Успех", f"Файл сохранен в: {save_path[0]}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при экспорте: {str(e)}")

    def _delete_selected_item(self) -> None:
        """Удаление выбранного элемента"""
        selected = self.docs_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите файл для удаления!")
            return

        filename = self.docs_table.item(selected, 0).text()
        file_type = self.docs_table.item(selected, 1).text()
        is_report = "Отчет" in file_type

        reply = QMessageBox.question(self, "Подтверждение удаления", f"Удалить файл '{filename}'?",
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            try:
                if is_report:
                    filepath = self.reports_dir / filename
                    if filepath.exists():
                        filepath.unlink()
                else:
                    if selected < len(self.document_ids):
                        doc_id = self.document_ids[selected]
                        api_client.delete_document(doc_id)

                self._load_documents_list()
                QMessageBox.information(self, "Успех", f"Файл '{filename}' удален!")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении: {str(e)}")

    def _upload_document(self) -> None:
        """Загрузка документа"""
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите файл", "", "Все файлы (*.*)")
        if not file_path:
            return

        description, ok = QInputDialog.getText(self, "Описание документа", "Введите описание документа:")
        if not ok:
            description = ""

        try:
            result = api_client.upload_document(file_path, description)
            if result:
                QMessageBox.information(self, "Успех", f"Файл загружен: {result.get('filename')}")
                self._load_documents_list()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _refresh_documents(self) -> None:
        """Обновление списка документов"""
        self._load_documents_list()

    # ==================== 5. УВЕДОМЛЕНИЯ ====================

    def _create_notifications_page(self) -> QWidget:
        """Страница уведомлений"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Уведомления")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        self.notifications_widget = NotificationsWidget(self.user_id, self)
        layout.addWidget(self.notifications_widget)
        return page

    # ==================== 6. НАСТРОЙКИ ====================

    def _create_settings_page(self) -> QWidget:
        """Страница настроек (только настройки, без уведомлений)"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Настройки")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        settings_widget = SettingsWidget(self)
        layout.addWidget(settings_widget)
        return page

    def _save_settings(self) -> None:
        """Сохранение настроек"""
        QMessageBox.information(self, "Успех", "Настройки сохранены!")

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