"""Диалог авторизации с выбором роли"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QComboBox, QWidget, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from client.api_client import api_client
from client.ui.styles import LOGIN_STYLE


class RoleComboBox(QComboBox):
    """Выпадающий список для выбора роли пользователя"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(48)
        self._setup_roles()

    def _setup_roles(self) -> None:
        """Заполнение списка доступными ролями"""
        self.clear()
        roles = [
            ("admin", "Администратор"), ("teacher", "Учитель"), ("student", "Ученик"),
            ("parent", "Родитель"), ("deputy", "Завуч"), ("security", "Охранник"),
            ("cashier", "Кассир"), ("librarian", "Библиотекарь"), ("director", "Директор")
        ]
        for value, label in roles:
            self.addItem(label, value)
        self.setCurrentIndex(0)

    def get_selected_role(self) -> str:
        """Получение выбранной роли"""
        return self.currentData()


class LoginDialog(QDialog):
    """Диалог входа в систему с аутентификацией"""

    login_successful = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.user_data = None
        self._setup_ui()
        self.setStyleSheet(LOGIN_STYLE)

    def _setup_ui(self) -> None:
        """Настройка пользовательского интерфейса диалога входа"""
        self.setWindowTitle("Study Core - Вход в систему")
        self.setMinimumSize(900, 550)
        self.resize(1000, 600)
        self.setModal(True)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Левая панель с градиентом
        left_panel = self._create_left_panel()
        # Правая панель с формой входа
        right_panel = self._create_right_panel()

        main_layout.addWidget(left_panel, stretch=1)
        main_layout.addWidget(right_panel, stretch=1)

    def _create_left_panel(self) -> QFrame:
        """Создание левой декоративной панели с логотипом"""
        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        study_core_block = QFrame()
        study_core_block.setObjectName("studyCoreBlock")
        study_core_block.setFixedSize(435, 210)
        block_layout = QHBoxLayout(study_core_block)
        block_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        study_core_label = QLabel("STUDY CORE")
        study_core_label.setObjectName("studyCoreLabel")
        block_layout.addWidget(study_core_label)

        left_layout.addWidget(study_core_block)
        return left_panel

    def _create_right_panel(self) -> QFrame:
        """Создание правой панели с формой авторизации"""
        right_panel = QFrame()
        right_panel.setObjectName("rightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        form_container = QFrame()
        form_container.setObjectName("formContainer")
        form_layout = QVBoxLayout(form_container)
        form_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)  # Добавляем центрирование
        form_layout.setSpacing(15)

        # Заголовок формы - центрируем
        form_title = QLabel("Авторизация")
        form_title.setObjectName("formTitle")
        form_title.setAlignment(Qt.AlignmentFlag.AlignCenter)  # Центрируем текст
        form_layout.addWidget(form_title)

        # Поле ввода логина
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Логин")
        form_layout.addWidget(self.login_input)

        # Поле ввода пароля
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.password_input)

        # Выбор роли
        self.role_combo = RoleComboBox()
        form_layout.addWidget(self.role_combo)

        # Чекбокс "Запомнить меня"
        self.remember_checkbox = QCheckBox("Запомнить меня")
        form_layout.addWidget(self.remember_checkbox)

        # Кнопка входа
        self.login_button = QPushButton("Войти")
        self.login_button.clicked.connect(self._on_login)
        form_layout.addWidget(self.login_button)

        right_layout.addWidget(form_container)
        return right_panel

    def _on_login(self) -> None:
        """Обработчик нажатия кнопки входа"""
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
                    roles_text = ", ".join(user_roles)
                    QMessageBox.warning(
                        self, "Ошибка",
                        f"У пользователя нет роли '{self.role_combo.currentText()}'\n"
                        f"Доступные роли: {roles_text}"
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
                    'available_roles': user_roles,
                    'patronymic': user.get('patronymic', '')
                }

                self.login_successful.emit(self.user_data)
                self.accept()
            else:
                QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка подключения: {str(e)}")

    def get_user_data(self) -> dict:
        """Получение данных авторизованного пользователя"""
        return self.user_data