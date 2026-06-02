"""Диалог авторизации - все роли"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QComboBox, QWidget,
    QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from client.api_client import api_client


# Стили для окна входа
LOGIN_STYLE = """
/* Главное окно */
QDialog {
    background-color: #F5F7FA;
}

/* ========== ЛЕВАЯ ПАНЕЛЬ (градиент) ========== */
#leftPanel {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #114F99, stop:1 #0B2249);
    border: none;
}

/* Металлический блок STUDY CORE */
#studyCoreBlock {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #EDF1F4, stop:0.35 #EDF1F4,
                                stop:0.51 #CAD3DC, stop:1 #CAD3DC);
    border-radius: 46px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

#studyCoreBlock:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #F0F4F7, stop:0.35 #F0F4F7,
                                stop:0.51 #D0D7DF, stop:1 #D0D7DF);
}

#studyCoreLabel {
    color: #0B2249;
    font-size: 42px;
    font-weight: bold;
    font-family: 'Segoe UI', 'Arial', sans-serif;
    letter-spacing: 4px;
    text-shadow: 2px 2px 4px rgba(255, 255, 255, 0.5);
}

/* ========== ПРАВАЯ ПАНЕЛЬ ========== */
#rightPanel {
    background-color: #FFFFFF;
}

/* Контейнер формы */
#formContainer {
    background-color: rgba(255, 255, 255, 0.05);
    border: 2px solid #5C5C5C;
    border-radius: 20px;
    padding: 40px;
    min-width: 380px;
    min-height: 450px;
}

/* Заголовок формы */
#formTitle {
    border: 2px solid #5C5C5C;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 18px;
    font-weight: 600;
    text-align: center;
    background-color: #FFFFFF;
    color: #1A2C3E;
    margin-bottom: 20px;
}

/* Поля ввода */
QLineEdit {
    border: 2px solid #5C5C5C;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 15px;
    background-color: #FFFFFF;
    min-height: 20px;
}

QLineEdit:focus {
    border-color: #114F99;
    outline: none;
}

QLineEdit::placeholder {
    color: #C6C6C8;
}

/* Красивый ComboBox для выбора роли */
QComboBox {
    border: 2px solid #5C5C5C;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 15px;
    background-color: #FFFFFF;
    min-height: 20px;
    color: #1A2C3E;
}

QComboBox:hover {
    border-color: #114F99;
    background-color: #F8F9FA;
}

QComboBox:focus {
    border-color: #114F99;
    outline: none;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border: none;
    width: 0px;
    height: 0px;
}

/* Выпадающий список */
QComboBox QAbstractItemView {
    border: 2px solid #114F99;
    border-radius: 12px;
    background-color: #FFFFFF;
    selection-background-color: #114F99;
    selection-color: white;
    outline: none;
    padding: 5px;
}

QComboBox QAbstractItemView::item {
    border-radius: 8px;
    padding: 10px 15px;
    margin: 2px;
    font-size: 14px;
}

QComboBox QAbstractItemView::item:hover {
    background-color: #E8F0FE;
    color: #114F99;
}

QComboBox QAbstractItemView::item:selected {
    background-color: #114F99;
    color: white;
}

/* Кнопка входа */
QPushButton {
    background-color: #66001F;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 12px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
}

QPushButton:hover {
    background-color: #4A0016;
}

/* Чекбокс */
QCheckBox {
    color: #5C5C5C;
    font-size: 14px;
    spacing: 10px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #5C5C5C;
    background-color: #FFFFFF;
}

QCheckBox::indicator:checked {
    background-color: #114F99;
    border-color: #114F99;
}

/* Скрыть рамку фокуса */
QLineEdit:focus, QPushButton:focus, QComboBox:focus, QCheckBox:focus {
    outline: none;
}
"""


class RoleComboBox(QComboBox):
    """Специализированный ComboBox для выбора роли с иконками - все роли"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(48)
        self.setup_roles()

    def setup_roles(self):
        """Настройка ролей с иконками - все роли"""
        self.clear()
        roles = [
            ("admin", "Администратор"),
            ("teacher", "Учитель"),
            ("student", "Ученик"),
            ("parent", "Родитель"),
            ("deputy", "Завуч"),
            ("security", "Охрана"),
            ("cashier", "Кассир"),
            ("librarian", "Библиотекарь"),
            ("director", "Директор"),
            ("staff", "Персонал"),
        ]

        for value, label in roles:
            self.addItem(f"{label}", value)
        self.setCurrentIndex(0)

    def get_selected_role(self):
        """Получить выбранную роль"""
        return self.currentData()


class LoginDialog(QDialog):
    """Окно авторизации - все роли"""

    login_successful = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.user_data = None
        self.setup_ui()
        self.setStyleSheet(LOGIN_STYLE)

    def setup_ui(self):
        self.setWindowTitle("STUDY CORE - Вход в систему")
        self.setMinimumSize(900, 550)
        self.resize(1000, 600)
        self.setModal(True)

        # Главный горизонтальный layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ===== ЛЕВАЯ ПАНЕЛЬ =====
        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")

        left_layout = QVBoxLayout(left_panel)
        left_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Металлический блок STUDY CORE
        study_core_block = QFrame()
        study_core_block.setObjectName("studyCoreBlock")
        study_core_block.setFixedSize(435, 210)

        block_layout = QHBoxLayout(study_core_block)
        block_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        study_core_label = QLabel("STUDY CORE")
        study_core_label.setObjectName("studyCoreLabel")
        study_core_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        block_layout.addWidget(study_core_label)
        left_layout.addWidget(study_core_block)

        # ===== ПРАВАЯ ПАНЕЛЬ =====
        right_panel = QFrame()
        right_panel.setObjectName("rightPanel")

        right_layout = QVBoxLayout(right_panel)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Контейнер формы
        form_container = QFrame()
        form_container.setObjectName("formContainer")
        form_layout = QVBoxLayout(form_container)
        form_layout.setSpacing(15)

        # Заголовок формы
        form_title = QLabel("Авторизация")
        form_title.setObjectName("formTitle")
        form_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout.addWidget(form_title)

        # Поле Логин
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Логин")
        form_layout.addWidget(self.login_input)

        # Поле Пароль
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.password_input)

        # Выбор роли
        self.role_combo = RoleComboBox()
        form_layout.addWidget(self.role_combo)

        # Запомнить меня
        self.remember_checkbox = QCheckBox("Запомнить меня")
        form_layout.addWidget(self.remember_checkbox)

        # Кнопка входа
        self.login_button = QPushButton("Войти")
        self.login_button.clicked.connect(self.on_login)
        form_layout.addWidget(self.login_button)

        right_layout.addWidget(form_container)

        # Собираем главный layout
        main_layout.addWidget(left_panel, stretch=1)
        main_layout.addWidget(right_panel, stretch=1)

    def on_login(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()
        role_name = self.role_combo.get_selected_role()

        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль")
            return

        try:
            result = api_client.login(login, password)

            if result and result.get("user"):
                user = result["user"]
                user_roles = user.get("roles", [])

                if role_name not in user_roles:
                    QMessageBox.warning(
                        self, "Ошибка",
                        f"У пользователя нет роли '{self.role_combo.currentText()}'\n"
                        f"Доступные роли: {', '.join(user_roles)}"
                    )
                    return

                self.user_data = {
                    'user_id': user['id'],
                    'login': user['login'],
                    'name': user['name'],
                    'surname': user['surname'],
                    'email': user.get('email', ''),
                    'phone': user.get('phone', ''),
                    'role': role_name,
                    'available_roles': user_roles
                }

                self.login_successful.emit(self.user_data)
                self.accept()
            else:
                QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка подключения: {str(e)}")

    def get_user_data(self):
        return self.user_data