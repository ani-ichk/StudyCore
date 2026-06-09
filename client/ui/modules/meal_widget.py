"""Модуль питания для всех ролей (кроме кассира)"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QSpinBox, QComboBox, QDialogButtonBox, QMessageBox,
    QApplication, QLineEdit, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPixmap
from datetime import datetime
import base64

from client.api_client import api_client


class MealWidget(QWidget):
    """Виджет питания для встраивания в страницы пользователей"""

    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(20)

        # Блок баланса и QR
        balance_row = QHBoxLayout()
        balance_row.setSpacing(20)

        # Баланс
        balance_group = QGroupBox("Мой баланс")
        balance_group.setStyleSheet("""
            QGroupBox {
                font-family: 'Anonymous Pro';
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #E5E9F0;
                border-radius: 12px;
                background-color: white;
                padding-top: 15px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 12px 0 12px;
            }
        """)
        balance_layout = QVBoxLayout(balance_group)
        balance_layout.setSpacing(10)
        balance_layout.setContentsMargins(15, 15, 15, 15)

        self.balance_label = QLabel()
        self.balance_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #28A745;")
        self.balance_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        balance_layout.addWidget(self.balance_label)

        self.topup_btn = QPushButton("Пополнить баланс")
        self.topup_btn.setMinimumHeight(40)
        self.topup_btn.setStyleSheet("""
            QPushButton {
                background-color: #28A745;
                color: white;
                border: none;
                border-radius: 8px;
                font-family: 'Anonymous Pro';
                font-size: 13px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton:hover { background-color: #218838; }
        """)
        self.topup_btn.clicked.connect(self.topup_balance)
        balance_layout.addWidget(self.topup_btn)

        balance_row.addWidget(balance_group, stretch=2)

        # QR-код талона питания
        qr_group = QGroupBox("Талон питания")
        qr_group.setStyleSheet("""
            QGroupBox {
                font-family: 'Anonymous Pro';
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #E5E9F0;
                border-radius: 12px;
                background-color: white;
                padding-top: 15px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 12px 0 12px;
            }
        """)
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qr_layout.setSpacing(10)
        qr_layout.setContentsMargins(15, 15, 15, 15)

        self.generate_qr_btn = QPushButton("Сгенерировать талон")
        self.generate_qr_btn.setMinimumHeight(40)
        self.generate_qr_btn.setStyleSheet("""
            QPushButton {
                background-color: #114F99;
                color: white;
                border: none;
                border-radius: 8px;
                font-family: 'Anonymous Pro';
                font-size: 13px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton:hover { background-color: #0B3D73; }
        """)
        self.generate_qr_btn.clicked.connect(self.generate_meal_qr)
        qr_layout.addWidget(self.generate_qr_btn)

        qr_container = QFrame()
        qr_container.setMinimumHeight(160)
        qr_container.setStyleSheet("""
            QFrame {
                background-color: #F8F9FA;
                border: 1px solid #E5E9F0;
                border-radius: 12px;
            }
        """)
        qr_container_layout = QVBoxLayout(qr_container)
        qr_container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.qr_label = QLabel()
        self.qr_label.setMinimumSize(140, 140)
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setStyleSheet("border: none; background-color: transparent;")
        self.qr_label.setText("QR-код\nдля оплаты")
        qr_container_layout.addWidget(self.qr_label)

        qr_layout.addWidget(qr_container)

        qr_info = QLabel("Покажите QR-код кассиру")
        qr_info.setStyleSheet("font-size: 11px; color: #6C7A8A;")
        qr_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qr_info.setWordWrap(True)
        qr_layout.addWidget(qr_info)

        balance_row.addWidget(qr_group, stretch=1)
        layout.addLayout(balance_row)

        # Меню на сегодня
        menu_group = QGroupBox("Меню на сегодня")
        menu_group.setStyleSheet("""
            QGroupBox {
                font-family: 'Anonymous Pro';
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #E5E9F0;
                border-radius: 12px;
                background-color: white;
                padding-top: 15px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 12px 0 12px;
            }
        """)
        menu_layout = QVBoxLayout(menu_group)
        menu_layout.setContentsMargins(15, 15, 15, 15)

        self.menu_label = QLabel()
        self.menu_label.setStyleSheet("font-size: 14px; padding: 10px; line-height: 1.6;")
        self.menu_label.setWordWrap(True)
        menu_layout.addWidget(self.menu_label)
        layout.addWidget(menu_group)

        # История транзакций
        history_title = QLabel("История операций")
        history_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 5px; font-family: 'Anonymous Pro';")
        layout.addWidget(history_title)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Дата", "Тип", "Сумма", "Назначение"])
        self.history_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #E5E9F0;
                border-radius: 10px;
                gridline-color: #E5E9F0;
                font-family: 'Anonymous Pro';
                font-size: 12px;
                alternate-background-color: #F8F9FA;
            }
            QTableWidget::item { padding: 8px; }
            QHeaderView::section {
                background-color: #F8F9FA;
                font-weight: 600;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #E5E9F0;
            }
        """)
        self.history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.setMinimumHeight(250)

        self.history_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.history_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.history_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.history_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self.history_table)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

    def load_data(self):
        """Загрузка всех данных"""
        self.load_balance()
        self.load_menu()
        self.load_history()

    def load_balance(self):
        """Загрузка баланса"""
        try:
            balance = api_client.get_meal_balance(self.user_id)
            self.balance_label.setText(f"{balance:.2f} руб.")
            return balance
        except Exception as e:
            print(f"Ошибка загрузки баланса: {e}")
            self.balance_label.setText("0.00 руб.")
            return 0

    def load_menu(self):
        """Загрузка меню на сегодня"""
        try:
            menu = api_client.get_today_menu()
            if menu:
                menu_text = f"Завтрак: {menu.get('breakfast', 'Не указано')}\n\n"
                menu_text += f"Обед: {menu.get('lunch', 'Не указано')}\n\n"
                menu_text += f"Полдник: {menu.get('snack', 'Не указано')}"
                self.menu_label.setText(menu_text)
            else:
                self.menu_label.setText("Меню на сегодня не загружено")
        except Exception as e:
            print(f"Ошибка загрузки меню: {e}")
            self.menu_label.setText("Ошибка загрузки меню")

    def load_history(self):
        """Загрузка истории транзакций"""
        try:
            transactions = api_client.get_meal_transactions(self.user_id, limit=50)
            self.history_table.setRowCount(len(transactions))
            for i, trans in enumerate(transactions):
                date_str = trans.get("timestamp", "")
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    pass
                self.history_table.setItem(i, 0, QTableWidgetItem(date_str))

                trans_type = trans.get("transaction_type", "")
                if trans_type == "DEPOSIT" or trans_type == "deposit":
                    type_text = "Пополнение"
                    type_color = QColor("#28A745")
                    amount_text = f"+{trans.get('amount', 0):.2f} руб."
                else:
                    type_text = "Списание"
                    type_color = QColor("#DC3545")
                    amount_text = f"-{trans.get('amount', 0):.2f} руб."

                type_item = QTableWidgetItem(type_text)
                type_item.setForeground(type_color)
                self.history_table.setItem(i, 1, type_item)

                amount_item = QTableWidgetItem(amount_text)
                amount_item.setForeground(type_color)
                self.history_table.setItem(i, 2, amount_item)
                self.history_table.setItem(i, 3, QTableWidgetItem(trans.get("description", "-")))

            self.history_table.resizeColumnsToContents()
        except Exception as e:
            print(f"Ошибка загрузки истории: {e}")

    def generate_meal_qr(self):
        """Генерация QR-кода для оплаты питания"""
        try:
            self.qr_label.setText("Генерация...")
            QApplication.processEvents()

            if not api_client.access_token:
                QMessageBox.warning(self, "Ошибка", "Нет авторизации. Перезайдите в систему.")
                self.qr_label.setText("Ошибка авторизации")
                return

            qr_result = api_client.generate_qr("attendance")

            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(130, 130, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                self.qr_label.setPixmap(scaled)
                self.qr_label.setText("")
                self.qr_label.setStyleSheet("border: none; background-color: transparent;")
                QMessageBox.information(self, "Успех", "Талон питания сгенерирован. Покажите QR-код кассиру.")
            else:
                self.qr_label.setText("Ошибка генерации")
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать талон питания")
        except Exception as e:
            print(f"Ошибка генерации QR: {e}")
            self.qr_label.setText("Ошибка")
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def topup_balance(self):
        """Пополнение баланса"""
        try:
            dialog = QDialog(self)
            dialog.setWindowTitle("Пополнение баланса")
            dialog.setMinimumWidth(350)
            dialog.setMaximumWidth(500)
            layout = QVBoxLayout(dialog)
            layout.setSpacing(15)
            layout.setContentsMargins(20, 20, 20, 20)

            layout.addWidget(QLabel("Сумма пополнения:"))
            amount_spin = QSpinBox()
            amount_spin.setRange(10, 10000)
            amount_spin.setValue(100)
            amount_spin.setSuffix(" руб.")
            amount_spin.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px; font-size: 14px;")
            layout.addWidget(amount_spin)

            layout.addWidget(QLabel("Способ оплаты:"))
            payment_method = QComboBox()
            payment_method.addItems(["Банковская карта", "СБП", "Наличные", "Банковский перевод"])
            payment_method.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px; font-size: 14px;")
            layout.addWidget(payment_method)

            layout.addWidget(QLabel("Комментарий (необязательно):"))
            comment_edit = QLineEdit()
            comment_edit.setPlaceholderText("Например: Пополнение на обед")
            comment_edit.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 8px; font-size: 14px;")
            layout.addWidget(comment_edit)

            buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
            buttons.accepted.connect(dialog.accept)
            buttons.rejected.connect(dialog.reject)
            layout.addWidget(buttons)

            if dialog.exec():
                amount = amount_spin.value()
                method = payment_method.currentText()
                comment = comment_edit.text().strip()
                description = f"Пополнение через {method}"
                if comment:
                    description += f" ({comment})"

                if api_client.topup_meal(self.user_id, amount, description):
                    QMessageBox.information(self, "Успех", f"Баланс пополнен на {amount} руб.")
                    self.load_balance()
                    self.load_history()
                    self._send_topup_notifications(amount)
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось пополнить баланс")
        except Exception as e:
            print(f"Ошибка пополнения: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _send_topup_notifications(self, amount: float) -> None:
        """Отправка уведомлений о пополнении баланса"""
        try:
            print(f"Отправка уведомлений о пополнении на {amount} руб.")

            user_info = api_client.get_user(self.user_id)
            if not user_info:
                user_info = api_client.get_current_user()

            if not user_info:
                user_info = {
                    "id": self.user_id,
                    "login": f"user_{self.user_id}",
                    "surname": "Пользователь",
                    "name": str(self.user_id),
                    "roles": []
                }

            user_name = f"{user_info.get('surname', '')} {user_info.get('name', '')}".strip()
            if not user_name:
                user_name = user_info.get('login', f'Пользователь {self.user_id}')

            print(f"Информация о пользователе: ID={self.user_id}, Имя={user_name}")

            # Уведомление самому пользователю
            result = api_client.create_notification(self.user_id, "MEAL", f"Ваш баланс пополнен на {amount:.2f} руб.")
            if result:
                print(f"Уведомление отправлено пользователю {self.user_id}")

            # Получаем всех пользователей
            users = api_client.get_users()

            # Уведомление библиотекарю
            librarian_ids = [u.get("id") for u in users if "librarian" in u.get("roles", [])]
            for librarian_id in librarian_ids:
                if librarian_id != self.user_id:
                    result = api_client.create_notification(
                        librarian_id,
                        "MEAL",
                        f"Пополнение баланса: {user_name} пополнил баланс на {amount:.2f} руб."
                    )
                    if result:
                        print(f"Уведомление отправлено библиотекарю {librarian_id}")

            # Уведомление кассиру
            cashier_ids = [u.get("id") for u in users if "cashier" in u.get("roles", [])]
            for cashier_id in cashier_ids:
                if cashier_id != self.user_id:
                    result = api_client.create_notification(
                        cashier_id,
                        "MEAL",
                        f"Пополнение баланса: {user_name} пополнил баланс на {amount:.2f} руб."
                    )
                    if result:
                        print(f"Уведомление отправлено кассиру {cashier_id}")

            # Уведомление охраннику
            security_ids = [u.get("id") for u in users if "security" in u.get("roles", [])]
            for security_id in security_ids:
                if security_id != self.user_id:
                    result = api_client.create_notification(
                        security_id,
                        "MEAL",
                        f"Пополнение баланса: {user_name} пополнил баланс на {amount:.2f} руб."
                    )
                    if result:
                        print(f"Уведомление отправлено охраннику {security_id}")

            print("Отправка уведомлений завершена")

        except Exception as e:
            print(f"Ошибка отправки уведомлений: {e}")
            import traceback
            traceback.print_exc()