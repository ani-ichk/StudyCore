"""Виджет настроек для всех ролей"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGroupBox, QCheckBox, QTabWidget, QPushButton, QMessageBox, \
    QLineEdit, QFormLayout
from PyQt6.QtCore import Qt

from client.api_client import api_client


class SettingsWidget(QWidget):
    """Виджет настроек приложения"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка пользовательского интерфейса"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        # Вкладка уведомлений
        notif_tab = self._create_notifications_tab()
        tabs.addTab(notif_tab, "Уведомления")

        # Вкладка безопасности
        security_tab = self._create_security_tab()
        tabs.addTab(security_tab, "Безопасность")

        layout.addWidget(tabs)

        save_btn = QPushButton("Сохранить настройки")
        save_btn.setFixedSize(200, 40)
        save_btn.setStyleSheet(self._button_style("success"))
        save_btn.clicked.connect(self._save_settings)
        layout.addWidget(save_btn)

        layout.addStretch()

    def _create_notifications_tab(self) -> QWidget:
        """Создание вкладки уведомлений"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        notif_group = QGroupBox("Типы уведомлений")
        notif_group.setStyleSheet(self._group_style())
        notif_group_layout = QVBoxLayout(notif_group)

        self.email_notif = QCheckBox("Email уведомления")
        self.email_notif.setChecked(True)
        self.sms_notif = QCheckBox("SMS уведомления")
        self.push_notif = QCheckBox("Push уведомления")
        self.push_notif.setChecked(True)

        notif_group_layout.addWidget(self.email_notif)
        notif_group_layout.addWidget(self.sms_notif)
        notif_group_layout.addWidget(self.push_notif)

        layout.addWidget(notif_group)
        layout.addStretch()
        return tab

    def _create_security_tab(self) -> QWidget:
        """Создание вкладки безопасности"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)

        password_group = QGroupBox("Смена пароля")
        password_group.setStyleSheet(self._group_style())
        password_layout = QFormLayout(password_group)
        password_layout.setSpacing(15)

        self.old_password_edit = QLineEdit()
        self.old_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.old_password_edit.setPlaceholderText("Введите текущий пароль")

        self.new_password_edit = QLineEdit()
        self.new_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password_edit.setPlaceholderText("Новый пароль (мин. 8 символов)")

        self.confirm_password_edit = QLineEdit()
        self.confirm_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_edit.setPlaceholderText("Подтвердите новый пароль")

        password_layout.addRow("Текущий пароль:", self.old_password_edit)
        password_layout.addRow("Новый пароль:", self.new_password_edit)
        password_layout.addRow("Подтверждение:", self.confirm_password_edit)

        change_password_btn = QPushButton("Сменить пароль")
        change_password_btn.setFixedSize(180, 45)
        change_password_btn.setStyleSheet(self._button_style("success"))
        change_password_btn.clicked.connect(self._change_password)
        password_layout.addRow("", change_password_btn)

        layout.addWidget(password_group)

        # Информация о безопасности
        info_group = QGroupBox("Рекомендации по безопасности")
        info_group.setStyleSheet(self._group_style())
        info_layout = QVBoxLayout(info_group)

        tips = [
            "Используйте пароль длиной не менее 8 символов",
            "Используйте заглавные и строчные буквы",
            "Добавьте цифры для надежности",
            "Не используйте одинаковые пароли на разных сервисах",
            "Регулярно меняйте пароль"
        ]

        for tip in tips:
            tip_label = QLabel(tip)
            tip_label.setStyleSheet("font-size: 13px; color: #6C7A8A; padding: 3px;")
            info_layout.addWidget(tip_label)

        layout.addWidget(info_group)
        layout.addStretch()
        return tab

    def _change_password(self) -> None:
        """Смена пароля"""
        old_password = self.old_password_edit.text().strip()
        new_password = self.new_password_edit.text().strip()
        confirm_password = self.confirm_password_edit.text().strip()

        if not old_password or not new_password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return

        if new_password != confirm_password:
            QMessageBox.warning(self, "Ошибка", "Новый пароль и подтверждение не совпадают!")
            return

        if len(new_password) < 8:
            QMessageBox.warning(self, "Ошибка", "Новый пароль должен содержать минимум 8 символов!")
            return

        try:
            result = api_client.change_password(old_password, new_password)
            if result:
                QMessageBox.information(self, "Успех", "Пароль успешно изменен!")
                self.old_password_edit.clear()
                self.new_password_edit.clear()
                self.confirm_password_edit.clear()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось изменить пароль. Проверьте текущий пароль.")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _save_settings(self) -> None:
        """Сохранение настроек"""
        QMessageBox.information(self, "Успех", "Настройки сохранены!")

    def _group_style(self) -> str:
        """Стиль для группы элементов"""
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

    def _tab_style(self) -> str:
        """Стиль для вкладок"""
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

    def _button_style(self, level: str = "primary") -> str:
        """Стиль для кнопки"""
        styles = {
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
            """
        }
        return styles.get(level, styles["success"])