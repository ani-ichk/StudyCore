# client/ui/components/wallet_widget.py
"""Виджет кошелька/питания с оплатой талоном"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox,
    QMessageBox, QFrame, QProgressBar, QComboBox, QSpinBox, QDialog,
    QFormLayout, QDialogButtonBox, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from datetime import datetime, timedelta


class PayByTicketDialog(QDialog):
    """Диалог оплаты по талончику с QR-кодом"""

    def __init__(self, user_name, current_balance, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Оплата по талончику - {user_name}")
        self.setFixedSize(500, 600)
        self.user_name = user_name
        self.current_balance = current_balance
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        title = QLabel("ОПЛАТА ПО ТАЛОНЧИКУ")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #114F99;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        balance_label = QLabel(f"Текущий баланс: {self.current_balance:.2f} руб.")
        balance_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #28A745; padding: 10px;")
        balance_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(balance_label)

        qr_label = QLabel()
        qr_label.setFixedSize(200, 200)
        qr_label.setStyleSheet("border: 1px solid #E5E9F0; border-radius: 12px; background-color: #F8F9FA;")
        qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qr_label.setText("QR-код талона")

        try:
            import qrcode
            from io import BytesIO
            import random
            ticket_id = random.randint(10000, 99999)
            qr_data = f"MEAL_TICKET:{ticket_id}:{self.user_name}:{int(datetime.now().timestamp())}"
            qr = qrcode.QRCode(version=1, box_size=10, border=4)
            qr.add_data(qr_data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="#114F99", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            pixmap = QPixmap()
            pixmap.loadFromData(buffer.getvalue())
            scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio)
            qr_label.setPixmap(scaled)
            qr_label.setText("")
        except:
            pass

        layout.addWidget(qr_label)

        info_group = QGroupBox("Информация о талоне")
        info_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 1px solid #E5E9F0;
                border-radius: 12px;
                background-color: white;
                padding-top: 15px;
            }
        """)
        info_layout = QFormLayout(info_group)
        info_layout.setSpacing(10)

        self.meal_type = QComboBox()
        self.meal_type.addItems([
            "🥣 Завтрак (85 руб.)",
            "🥗 Обед (120 руб.)",
            "🍎 Полдник (75 руб.)",
            "🍽️ Комплексный обед (200 руб.)"
        ])
        self.meal_type.currentTextChanged.connect(self.update_amount)

        self.amount_label = QLabel("85 руб.")
        self.amount_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #28A745;")

        info_layout.addRow("Тип питания:", self.meal_type)
        info_layout.addRow("Сумма к оплате:", self.amount_label)

        layout.addWidget(info_group)

        pay_btn = QPushButton("Подтвердить оплату")
        pay_btn.setFixedSize(200, 45)
        pay_btn.setStyleSheet(
            "background-color: #28A745; color: white; border-radius: 8px; font-size: 14px; font-weight: bold;")
        pay_btn.clicked.connect(self.confirm_payment)
        layout.addWidget(pay_btn)

        close_btn = QPushButton("Закрыть")
        close_btn.setFixedSize(150, 35)
        close_btn.setStyleSheet("background-color: #6C7A8A; color: white; border-radius: 8px;")
        close_btn.clicked.connect(self.reject)
        layout.addWidget(close_btn)

    def update_amount(self):
        meal_prices = {
            "🥣 Завтрак (85 руб.)": 85,
            "🥗 Обед (120 руб.)": 120,
            "🍎 Полдник (75 руб.)": 75,
            "🍽️ Комплексный обед (200 руб.)": 200
        }
        amount = meal_prices.get(self.meal_type.currentText(), 85)
        self.amount_label.setText(f"{amount} руб.")

    def confirm_payment(self):
        meal_prices = {
            "🥣 Завтрак (85 руб.)": 85,
            "🥗 Обед (120 руб.)": 120,
            "🍎 Полдник (75 руб.)": 75,
            "🍽️ Комплексный обед (200 руб.)": 200
        }
        amount = meal_prices.get(self.meal_type.currentText(), 85)

        reply = QMessageBox.question(
            self, "Подтверждение оплаты",
            f"Подтвердите оплату:\n\n"
            f"🍽️ {self.meal_type.currentText()}\n"
            f"💰 Сумма: {amount} руб.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, "Успех",
                                    f"✅ Оплата произведена!\n\n"
                                    f"🍽️ {self.meal_type.currentText()}\n"
                                    f"💰 Списано: {amount} руб.\n\n"
                                    f"⚠️ ТЕСТОВЫЙ РЕЖИМ")
            self.accept()


class WalletWidget(QWidget):
    """Виджет кошелька/питания"""

    def __init__(self, user_id: int, user_role: str, student_id: int = None, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.user_role = user_role
        self.student_id = student_id
        self.is_admin = user_role in ["admin", "cashier", "teacher", "deputy"]

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("💳 Кошелек / Питание")
        title.setStyleSheet("font-size: 24px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        # Баланс
        balance_group = QGroupBox("Мой баланс")
        balance_group.setStyleSheet(self._group_style())
        balance_layout = QVBoxLayout(balance_group)

        self.balance_label = QLabel("Баланс: 0 руб.")
        self.balance_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #28A745; padding: 15px;")
        self.balance_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        balance_layout.addWidget(self.balance_label)

        # Кнопки действий
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)

        self.topup_btn = QPushButton("Пополнить баланс")
        self.topup_btn.setFixedSize(180, 40)
        self.topup_btn.setStyleSheet("background-color: #28A745; color: white; border-radius: 8px; font-weight: bold;")
        self.topup_btn.clicked.connect(self.topup_balance)
        actions_layout.addWidget(self.topup_btn)

        self.ticket_btn = QPushButton("Оплата по талончику")
        self.ticket_btn.setFixedSize(180, 40)
        self.ticket_btn.setStyleSheet("background-color: #114F99; color: white; border-radius: 8px; font-weight: bold;")
        self.ticket_btn.clicked.connect(self.pay_by_ticket)
        actions_layout.addWidget(self.ticket_btn)

        balance_layout.addLayout(actions_layout)
        layout.addWidget(balance_group)

        # Меню на сегодня
        menu_group = QGroupBox("Меню на сегодня")
        menu_group.setStyleSheet(self._group_style())
        menu_layout = QVBoxLayout(menu_group)

        today_menu = [
            "🥣 ЗАВТРАК (8:30-9:00): Каша рисовая с маслом, чай, булочка с маслом",
            "🥗 ОБЕД (11:30-12:30): Салат овощной, борщ, котлета с пюре, компот, хлеб",
            "🍎 ПОЛДНИК (14:00-14:30): Йогурт питьевой, яблоко, печенье"
        ]
        for item in today_menu:
            menu_label = QLabel(item)
            menu_label.setStyleSheet("font-size: 13px; padding: 5px;")
            menu_layout.addWidget(menu_label)

        layout.addWidget(menu_group)

        # История операций
        history_title = QLabel("История операций")
        history_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(history_title)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Дата", "Тип", "Сумма", "Назначение"])
        self.history_table.setStyleSheet(self._table_style())
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.history_table.setMinimumHeight(200)
        layout.addWidget(self.history_table)

        warning = QLabel("⚠️ ТЕСТОВЫЕ ДАННЫЕ: для реальной работы подключите БД")
        warning.setStyleSheet("color: #FFA500; font-size: 11px; margin-top: 10px;")
        layout.addWidget(warning)

    def load_data(self):
        test_balance = 850.50
        self.balance_label.setText(f"Баланс: {test_balance:.2f} руб.")

        test_transactions = [
            {"date": datetime.now() - timedelta(days=1), "type": "Пополнение", "amount": 500, "desc": "Пополнение через банковскую карту"},
            {"date": datetime.now() - timedelta(days=2), "type": "Оплата талоном", "amount": 85, "desc": "Завтрак (талон #12345)"},
            {"date": datetime.now() - timedelta(days=3), "type": "Списание", "amount": 120, "desc": "Обед в столовой"},
            {"date": datetime.now() - timedelta(days=4), "type": "Оплата талоном", "amount": 75, "desc": "Полдник (талон #12346)"},
        ]

        self.history_table.setRowCount(len(test_transactions))
        for i, trans in enumerate(test_transactions):
            self.history_table.setItem(i, 0, QTableWidgetItem(trans["date"].strftime("%d.%m.%Y %H:%M")))
            self.history_table.setItem(i, 1, QTableWidgetItem(trans["type"]))

            amount_str = f"+{trans['amount']:.2f}" if trans["type"] == "Пополнение" else f"-{trans['amount']:.2f}"
            amount_item = QTableWidgetItem(f"{amount_str} руб.")
            if trans["type"] == "Пополнение":
                amount_item.setForeground(QColor("#28A745"))
            elif trans["type"] == "Оплата талоном":
                amount_item.setForeground(QColor("#114F99"))
            else:
                amount_item.setForeground(QColor("#DC3545"))
            self.history_table.setItem(i, 2, amount_item)
            self.history_table.setItem(i, 3, QTableWidgetItem(trans["desc"]))

    def topup_balance(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Пополнение баланса")
        dialog.setFixedSize(400, 300)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(f"Текущий баланс: 850.50 руб."))

        amount_spin = QSpinBox()
        amount_spin.setRange(10, 10000)
        amount_spin.setValue(100)
        amount_spin.setSuffix(" руб.")
        layout.addWidget(amount_spin)

        payment_method = QComboBox()
        payment_method.addItems(["Банковская карта", "СБП", "Наличные"])
        layout.addWidget(payment_method)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec():
            QMessageBox.information(self, "Успех", f"Баланс пополнен на {amount_spin.value()} руб. через {payment_method.currentText()}!\n\n⚠️ ТЕСТОВЫЙ РЕЖИМ")

    def pay_by_ticket(self):
        dialog = PayByTicketDialog(850.50, self)
        if dialog.exec():
            data = dialog.get_data()
            QMessageBox.information(self, "Оплата",
                f"Оплата по талону #{data['ticket_number']}\n"
                f"Тип: {data['meal_type']}\n"
                f"Сумма: {data['amount']} руб.\n\n"
                f"ТЕСТОВЫЙ РЕЖИМ: данные не сохранены в БД")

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