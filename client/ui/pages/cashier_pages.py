"""Главное окно для кассира - работа только через API"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QLineEdit, QGroupBox, QFormLayout, QDialog, QDialogButtonBox,
    QComboBox, QSpinBox, QDoubleSpinBox, QTabWidget, QTextEdit,
    QFileDialog, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor
from datetime import datetime

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow


class CashWithdrawDialog(QDialog):
    def __init__(self, student_info: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Терминал оплаты")
        self.setFixedSize(450, 400)
        self.student_info = student_info
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        info_group = QGroupBox("Информация об ученике")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)

        info_layout.addRow("ФИО:", QLabel(self.student_info['name']))
        info_layout.addRow("Класс:", QLabel(self.student_info['class']))
        balance_label = QLabel(f"{self.student_info['balance']:.2f} руб.")
        balance_label.setStyleSheet("color: #28A745; font-weight: bold;")
        info_layout.addRow("💰 Баланс:", balance_label)

        layout.addWidget(info_group)

        form_group = QGroupBox("Списание средств")
        form_group.setStyleSheet(self._group_style())
        form_layout = QFormLayout(form_group)

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(10, self.student_info['balance'])
        self.amount_spin.setValue(min(100, self.student_info['balance']))
        self.amount_spin.setSuffix(" руб.")

        self.meal_type = QComboBox()
        self.meal_type.addItems(["🥣 Завтрак (85 руб.)", "🥗 Обед (120 руб.)", "🍎 Полдник (75 руб.)", "🍽️ Комплексный обед (200 руб.)", "Другое"])
        self.meal_type.currentTextChanged.connect(self.on_meal_type_changed)

        self.description_edit = QLineEdit()
        self.description_edit.setPlaceholderText("Назначение списания")

        form_layout.addRow("Сумма:", self.amount_spin)
        form_layout.addRow("Тип питания:", self.meal_type)
        form_layout.addRow("Назначение:", self.description_edit)

        layout.addWidget(form_group)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setStyleSheet("background-color: #6C7A8A; color: white; border-radius: 8px; padding: 10px;")
        cancel_btn.clicked.connect(self.reject)
        pay_btn = QPushButton("✅ Оплатить")
        pay_btn.setStyleSheet("background-color: #28A745; color: white; border-radius: 8px; padding: 10px; font-weight: bold;")
        pay_btn.clicked.connect(self.accept)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(pay_btn)
        layout.addLayout(btn_layout)

    def on_meal_type_changed(self, text):
        meal_prices = {
            "🥣 Завтрак (85 руб.)": 85,
            "🥗 Обед (120 руб.)": 120,
            "🍎 Полдник (75 руб.)": 75,
            "🍽️ Комплексный обед (200 руб.)": 200
        }
        if text in meal_prices:
            self.amount_spin.setValue(meal_prices[text])
            self.description_edit.setText(text.split(" (")[0])

    def get_data(self):
        return {
            'amount': self.amount_spin.value(),
            'meal_type': self.meal_type.currentText(),
            'description': self.description_edit.text() or f"Списание: {self.meal_type.currentText()}"
        }

    def _group_style(self):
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
    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="cashier", available_roles=None, email="", phone=""):
        if available_roles is None:
            available_roles = ["cashier"]
        self.current_student = None
        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone)
        self.role_changed.connect(self.switch_role)
        self.create_pages()

    def switch_role(self, new_role):
        print(f"CashierMainWindow: передаем сигнал смены роли на {new_role}")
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
            ("🏪 Терминал оплаты", 0),
            ("🚪 Пропускная система", 1),
            ("📋 История операций", 2),
            ("🍽️ Управление меню", 3),
            ("📊 Отчеты", 4),
            ("⚙️ Настройки", 5),
            ("👤 Мой профиль", 6)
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
            0: self.create_terminal_page(),
            1: self.create_attendance_page(),
            2: self.create_history_page(),
            3: self.create_menu_page(),
            4: self.create_reports_page(),
            5: self.create_settings_page(),
            6: self.create_profile_page(),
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

    # ==================== 0. ТЕРМИНАЛ ОПЛАТЫ ====================
    def create_terminal_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🏪 Терминал оплаты питания")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        # Поиск ученика
        search_group = QGroupBox("Поиск ученика")
        search_group.setStyleSheet(self._group_style())
        search_layout = QHBoxLayout(search_group)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите ID, логин или ФИО ученика")
        self.search_input.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 10px;")
        search_layout.addWidget(self.search_input)

        search_btn = QPushButton("🔍 Найти")
        search_btn.setStyleSheet(self._button_style_primary())
        search_btn.clicked.connect(self.find_student)
        search_layout.addWidget(search_btn)

        layout.addWidget(search_group)

        # Информация об ученике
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
        self.student_balance_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #28A745; margin-top: 10px;")
        info_layout.addWidget(self.student_balance_label)

        withdraw_btn = QPushButton("💸 Списать средства")
        withdraw_btn.setStyleSheet(self._button_style_danger())
        withdraw_btn.setFixedSize(200, 45)
        withdraw_btn.clicked.connect(self.withdraw_balance)
        info_layout.addWidget(withdraw_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.student_info_group)

        # Быстрые кнопки
        quick_group = QGroupBox("Быстрые операции")
        quick_group.setStyleSheet(self._group_style())
        quick_layout = QHBoxLayout(quick_group)

        quick_prices = [
            ("🥣 Завтрак\n85 руб.", 85),
            ("🥗 Обед\n120 руб.", 120),
            ("🍎 Полдник\n75 руб.", 75),
            ("🍽️ Комплекс\n200 руб.", 200),
        ]

        for text, amount in quick_prices:
            btn = QPushButton(text)
            btn.setFixedSize(100, 60)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #F8F9FA;
                    border: 1px solid #E5E9F0;
                    border-radius: 8px;
                    font-size: 12px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #E8F0FE;
                    border-color: #114F99;
                }
            """)
            btn.clicked.connect(lambda checked, a=amount: self.quick_withdraw(a))
            quick_layout.addWidget(btn)

        layout.addWidget(quick_group)
        layout.addStretch()
        return page

    def find_student(self):
        search_text = self.search_input.text().strip().lower()
        if not search_text:
            QMessageBox.warning(self, "Ошибка", "Введите ID, логин или ФИО ученика")
            return

        # Получаем список пользователей
        users = api_client.get_users()
        students = [u for u in users if "student" in u.get("roles", [])]

        found = None
        for s in students:
            if (search_text == str(s.get("id", "")) or
                search_text == s.get("login", "").lower() or
                search_text in f"{s.get('surname', '')} {s.get('name', '')}".lower()):
                found = s
                break

        if found:
            balance = api_client.get_meal_balance(found["id"])
            self.current_student = {
                "id": found["id"],
                "name": found["name"],
                "surname": found["surname"],
                "class": "5А",  # TODO: Получать класс из БД
                "balance": balance,
                "login": found["login"]
            }
            self.student_name_label.setText(f"{found['surname']} {found['name']}")
            self.student_class_label.setText(f"Класс: 5А")
            self.student_balance_label.setText(f"💰 Баланс: {balance:.2f} руб.")
            self.student_info_group.setVisible(True)
            self.search_input.setText(f"{found['surname']} {found['name']}")
        else:
            QMessageBox.warning(self, "Ошибка", "Ученик не найден")
            self.student_info_group.setVisible(False)

    def withdraw_balance(self):
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Сначала найдите ученика")
            return

        if self.current_student['balance'] <= 0:
            QMessageBox.warning(self, "Ошибка", "Недостаточно средств на балансе ученика!")
            return

        student_info = {
            'name': f"{self.current_student['surname']} {self.current_student['name']}",
            'class': self.current_student['class'],
            'balance': self.current_student['balance']
        }

        dialog = CashWithdrawDialog(student_info, self)
        if dialog.exec():
            data = dialog.get_data()
            amount = data['amount']

            if amount > self.current_student['balance']:
                QMessageBox.warning(self, "Ошибка", "Недостаточно средств")
                return

            # TODO: Реализовать API для списания средств
            # if api_client.withdraw_meal(self.current_student["id"], amount, data['description']):
            #     self.current_student['balance'] -= amount
            #     self.student_balance_label.setText(f"💰 Баланс: {self.current_student['balance']:.2f} руб.")
            #     QMessageBox.information(self, "Успех", f"✅ Списано {amount} руб.\nОстаток: {self.current_student['balance']:.2f} руб.")
            # else:
            #     QMessageBox.warning(self, "Ошибка", "Не удалось списать средства")

            QMessageBox.information(self, "Успех", f"✅ Списано {amount} руб.\n⚠️ Функция в разработке")

    def quick_withdraw(self, amount):
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Сначала найдите ученика")
            return

        if self.current_student['balance'] < amount:
            QMessageBox.warning(self, "Ошибка", f"Недостаточно средств! Баланс: {self.current_student['balance']:.2f} руб.")
            return

        meal_map = {85: "Завтрак", 120: "Обед", 75: "Полдник", 200: "Комплексный обед"}
        meal_type = meal_map.get(amount, "Питание")

        reply = QMessageBox.question(self, "Подтверждение",
            f"Списать {amount} руб. за {meal_type}?\n"
            f"Ученик: {self.current_student['surname']} {self.current_student['name']}\n"
            f"Баланс после списания: {self.current_student['balance'] - amount:.2f} руб.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            # TODO: Реализовать API
            QMessageBox.information(self, "Успех", f"✅ Списано {amount} руб. за {meal_type}\n⚠️ Функция в разработке")

    # ==================== 1. ПРОПУСКНАЯ СИСТЕМА ====================
    def create_attendance_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🚪 Пропускная система")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        qr_group = QGroupBox("Мой QR-код для входа в школу")
        qr_group.setStyleSheet(self._group_style())
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.generate_qr_btn = QPushButton("🎫 Сгенерировать QR-код")
        self.generate_qr_btn.setFixedSize(250, 45)
        self.generate_qr_btn.setStyleSheet(self._button_style_success())
        self.generate_qr_btn.clicked.connect(self.generate_qr)
        qr_layout.addWidget(self.generate_qr_btn)

        self.qr_label = QLabel()
        self.qr_label.setFixedSize(200, 200)
        self.qr_label.setStyleSheet("border: 1px solid #E5E9F0; border-radius: 12px; background-color: #F8F9FA;")
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setText("QR-код будет здесь")
        qr_layout.addWidget(self.qr_label)

        info_label = QLabel("ℹ️ QR-код действителен 10 минут. Покажите его охраннику для прохода.")
        info_label.setStyleSheet("font-size: 12px; color: #6C7A8A;")
        qr_layout.addWidget(info_label)

        layout.addWidget(qr_group)
        layout.addStretch()
        return page

    def generate_qr(self):
        try:
            import base64
            from PyQt6.QtGui import QPixmap
            qr_result = api_client.generate_qr("attendance")
            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio)
                self.qr_label.setPixmap(scaled)
                self.qr_label.setText("")
                QMessageBox.information(self, "Успех", f"QR-код сгенерирован!\nДействителен до: {qr_result.get('expires_at', '')}")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 2. ИСТОРИЯ ОПЕРАЦИЙ ====================
    def create_history_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📋 История операций")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        filter_group = QGroupBox("Фильтры")
        filter_group.setStyleSheet(self._group_style())
        filter_layout = QHBoxLayout(filter_group)

        filter_layout.addWidget(QLabel("Ученик:"))
        self.history_student_combo = QComboBox()
        self.history_student_combo.addItem("Все ученики", "all")
        # Загружаем учеников
        users = api_client.get_users()
        students = [u for u in users if "student" in u.get("roles", [])]
        for s in students:
            self.history_student_combo.addItem(f"{s.get('surname', '')} {s.get('name', '')}", s.get("id"))
        filter_layout.addWidget(self.history_student_combo)

        filter_layout.addWidget(QLabel("Тип:"))
        self.history_type_combo = QComboBox()
        self.history_type_combo.addItems(["Все", "Списание", "Пополнение"])
        filter_layout.addWidget(self.history_type_combo)

        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.setStyleSheet(self._button_style_primary())
        refresh_btn.clicked.connect(self.load_history)
        filter_layout.addWidget(refresh_btn)

        layout.addWidget(filter_group)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels(["Дата", "Ученик", "Тип", "Сумма", "Назначение"])
        self.history_table.setStyleSheet(self._table_style())
        self.history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.history_table)

        self.load_history()
        return page

    def load_history(self):
        # TODO: Получать через API
        self.history_table.setRowCount(0)

    # ==================== 3. УПРАВЛЕНИЕ МЕНЮ ====================
    def create_menu_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🍽️ Управление меню питания")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        info_label = QLabel("Функция управления меню в разработке")
        info_label.setStyleSheet("font-size: 16px; color: #6C7A8A; padding: 50px;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_label)

        return page

    # ==================== 4. ОТЧЕТЫ ====================
    def create_reports_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📊 Отчеты по питанию")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        stats_group = QGroupBox("Общая статистика")
        stats_group.setStyleSheet(self._group_style())
        stats_layout = QVBoxLayout(stats_group)

        users = api_client.get_users()
        students = [u for u in users if "student" in u.get("roles", [])]
        total_students = len(students)

        stats_layout.addWidget(QLabel(f"👥 Всего учеников: {total_students}"))
        layout.addWidget(stats_group)

        export_btn = QPushButton("📎 Экспортировать отчет")
        export_btn.setStyleSheet(self._button_style_primary())
        export_btn.clicked.connect(lambda: QMessageBox.information(self, "Экспорт", "Функция экспорта в разработке"))
        layout.addWidget(export_btn)

        return page

    # ==================== 5. НАСТРОЙКИ ====================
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

        self.notif_payments = QCheckBox("💳 О платежах")
        self.notif_low_balance = QCheckBox("⚠️ О низком балансе")
        self.notif_menu_changes = QCheckBox("🍽️ Об изменениях меню")

        self.notif_payments.setChecked(True)
        self.notif_low_balance.setChecked(True)
        self.notif_menu_changes.setChecked(True)

        notif_group_layout.addWidget(self.notif_payments)
        notif_group_layout.addWidget(self.notif_low_balance)
        notif_group_layout.addWidget(self.notif_menu_changes)

        notif_layout.addWidget(notif_group)
        notif_layout.addStretch()
        tabs.addTab(notif_tab, "🔔 Уведомления")

        layout.addWidget(tabs)

        save_btn = QPushButton("💾 Сохранить настройки")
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