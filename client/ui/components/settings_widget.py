# client/ui/components/settings_widget.py
"""Виджет настроек для всех пользователей"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGroupBox, QLineEdit, QComboBox, QCheckBox, QTabWidget,
    QMessageBox, QSlider, QFontComboBox, QSpinBox, QFormLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class SettingsWidget(QWidget):
    """Виджет настроек"""

    settings_changed = pyqtSignal()

    def __init__(self, user_id: int, user_role: str, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.user_role = user_role
        self.is_admin = user_role in ["admin", "teacher", "deputy", "director"]

        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Настройки")
        title.setStyleSheet("font-size: 24px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #E5E9F0;
                border-radius: 12px;
                background: white;
            }
            QTabBar::tab {
                padding: 10px 20px;
                font-family: 'Anonymous Pro';
                font-size: 13px;
            }
        """)

        # Вкладка "Профиль"
        self.profile_tab = self.create_profile_tab()
        self.tab_widget.addTab(self.profile_tab, "👤 Профиль")

        # Вкладка "Уведомления"
        self.notifications_tab = self.create_notifications_tab()
        self.tab_widget.addTab(self.notifications_tab, "Уведомления")

        # Вкладка "Интерфейс"
        self.interface_tab = self.create_interface_tab()
        self.tab_widget.addTab(self.interface_tab, "Интерфейс")

        # Вкладка "Питание"
        self.meal_tab = self.create_meal_settings_tab()
        self.tab_widget.addTab(self.meal_tab, "Питание")

        # Вкладка "Безопасность"
        self.security_tab = self.create_security_tab()
        self.tab_widget.addTab(self.security_tab, "Безопасность")

        # Системная вкладка (только для админов)
        if self.is_admin:
            self.system_tab = self.create_system_tab()
            self.tab_widget.addTab(self.system_tab, "Системные")

        layout.addWidget(self.tab_widget)

        save_btn = QPushButton("Сохранить настройки")
        save_btn.setFixedSize(200, 40)
        save_btn.setStyleSheet("background-color: #28A745; color: white; border-radius: 8px; font-size: 14px;")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        warning = QLabel("⚠️ ТЕСТОВЫЕ ДАННЫЕ: для реальной работы подключите БД")
        warning.setStyleSheet("color: #FFA500; font-size: 11px;")
        layout.addWidget(warning)

    def create_profile_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("email@example.com")
        form_layout.addRow("Email:", self.email_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+7 (999) 123-45-67")
        form_layout.addRow("Телефон:", self.phone_input)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Светлая", "Темная", "Системная"])
        form_layout.addRow("Тема:", self.theme_combo)

        layout.addWidget(form_widget)
        layout.addStretch()
        return tab

    def create_notifications_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)

        self.notif_grade = QCheckBox("Уведомления об оценках")
        self.notif_meal = QCheckBox("Уведомления о питании")
        self.notif_attendance = QCheckBox("Уведомления о посещаемости")
        self.notif_library = QCheckBox("Уведомления о библиотеке")
        self.notif_schedule = QCheckBox("Уведомления о расписании")
        self.notif_general = QCheckBox("Общие уведомления")

        layout.addWidget(self.notif_grade)
        layout.addWidget(self.notif_meal)
        layout.addWidget(self.notif_attendance)
        layout.addWidget(self.notif_library)
        layout.addWidget(self.notif_schedule)
        layout.addWidget(self.notif_general)

        layout.addStretch()
        return tab

    def create_interface_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(QFont("Anonymous Pro"))
        form_layout.addRow("Шрифт:", self.font_combo)

        self.font_size = QSpinBox()
        self.font_size.setRange(10, 20)
        self.font_size.setValue(12)
        form_layout.addRow("Размер шрифта:", self.font_size)

        self.animation_check = QCheckBox("Включить анимацию")
        self.animation_check.setChecked(True)
        form_layout.addRow("Анимация:", self.animation_check)

        layout.addWidget(form_widget)
        layout.addStretch()
        return tab

    def create_meal_settings_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.auto_payment = QCheckBox("Автоматическое списание при покупке")
        self.auto_payment.setChecked(True)
        form_layout.addRow("", self.auto_payment)

        self.meal_notify = QCheckBox("Уведомлять о списании средств")
        self.meal_notify.setChecked(True)
        form_layout.addRow("", self.meal_notify)

        self.low_balance = QSpinBox()
        self.low_balance.setRange(50, 500)
        self.low_balance.setValue(100)
        self.low_balance.setSuffix(" руб.")
        form_layout.addRow("Уведомлять при балансе ниже:", self.low_balance)

        layout.addWidget(form_widget)
        layout.addStretch()
        return tab

    def create_security_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)

        change_pass_btn = QPushButton("Сменить пароль")
        change_pass_btn.setFixedSize(200, 40)
        change_pass_btn.setStyleSheet("background-color: #114F99; color: white; border-radius: 8px;")
        change_pass_btn.clicked.connect(self.change_password)
        layout.addWidget(change_pass_btn)

        self.two_factor = QCheckBox("Включить двухфакторную аутентификацию")
        form_layout = QFormLayout()
        form_layout.addRow("", self.two_factor)
        layout.addLayout(form_layout)

        layout.addStretch()
        return tab

    def create_system_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)

        backup_btn = QPushButton("Создать резервную копию")
        backup_btn.setFixedSize(200, 35)
        backup_btn.setStyleSheet("background-color: #114F99; color: white; border-radius: 8px;")
        backup_btn.clicked.connect(lambda: QMessageBox.information(self, "Резервное копирование", "Функция в разработке"))
        layout.addWidget(backup_btn)

        restore_btn = QPushButton("Восстановить из резервной копии")
        restore_btn.setFixedSize(250, 35)
        restore_btn.setStyleSheet("background-color: #FFA500; color: white; border-radius: 8px;")
        restore_btn.clicked.connect(lambda: QMessageBox.information(self, "Восстановление", "Функция в разработке"))
        layout.addWidget(restore_btn)

        clear_cache_btn = QPushButton("Очистить кэш")
        clear_cache_btn.setFixedSize(150, 35)
        clear_cache_btn.setStyleSheet("background-color: #DC3545; color: white; border-radius: 8px;")
        clear_cache_btn.clicked.connect(lambda: QMessageBox.information(self, "Очистка кэша", "Кэш очищен"))
        layout.addWidget(clear_cache_btn)

        layout.addStretch()
        return tab

    def load_settings(self):
        self.email_input.setText("user@school.ru")
        self.phone_input.setText("+7 (999) 123-45-67")
        self.theme_combo.setCurrentIndex(0)

        self.notif_grade.setChecked(True)
        self.notif_meal.setChecked(True)
        self.notif_attendance.setChecked(True)
        self.notif_library.setChecked(True)
        self.notif_schedule.setChecked(True)
        self.notif_general.setChecked(True)

    def save_settings(self):
        QMessageBox.information(self, "Успех", "Настройки сохранены!\n\n⚠️ ТЕСТОВЫЙ РЕЖИМ")
        self.settings_changed.emit()

    def change_password(self):
        QMessageBox.information(self, "Смена пароля", "Функция смены пароля в разработке")