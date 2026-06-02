"""
Главный файл запуска приложения
"""
import sys
from pathlib import Path

# Добавляем корень проекта в путь
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PyQt6.QtWidgets import QApplication, QDialog
from client.ui.dialogs.login_dialog import LoginDialog
from client.ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Школьная информационная система")

    # Показываем окно входа
    login_dialog = LoginDialog()

    if login_dialog.exec() == QDialog.DialogCode.Accepted:
        user_data = login_dialog.get_user_data()

        # Открываем главное окно
        main_window = MainWindow(
            user_id=user_data['user_id'],
            user_name=user_data['name'],
            user_surname=user_data['surname']
        )

        # Подключаем сигнал выхода
        main_window.logout_signal.connect(lambda: main_window.close() or login_dialog.show())

        main_window.show()
        sys.exit(app.exec())
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()