"""Компонент аватарки пользователя"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog, QMessageBox
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QPainter, QBrush, QColor, QFont
import os
from pathlib import Path


# TODO: В реальном приложении загружать аватарки из БД
# from server.crud.read_methods import get_user_avatar, save_user_avatar


class AvatarWidget(QWidget):
    """Виджет аватарки пользователя"""

    avatar_changed = pyqtSignal(str)  # Сигнал об изменении аватарки

    def __init__(self, user_id: int, user_name: str, user_surname: str, size: int = 100, editable: bool = False,
                 parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.user_name = user_name
        self.user_surname = user_surname
        self.size = size
        self.editable = editable
        self.current_avatar_path = None

        self.setup_ui()
        self.load_avatar()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(5)

        # Контейнер для аватарки
        self.avatar_container = QLabel()
        self.avatar_container.setFixedSize(self.size, self.size)
        self.avatar_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.avatar_container.setStyleSheet(f"""
            QLabel {{
                background-color: #E8F0FE;
                border-radius: {self.size // 2}px;
                border: 2px solid #114F99;
            }}
        """)

        # Иконка пользователя по умолчанию
        self.default_icon = self.create_default_avatar()
        self.avatar_container.setPixmap(self.default_icon)

        layout.addWidget(self.avatar_container)

        # Кнопка смены аватарки (если доступно)
        if self.editable:
            self.change_btn = QPushButton("Сменить аватар")
            self.change_btn.setFixedSize(100, 25)
            self.change_btn.setStyleSheet("""
                QPushButton {
                    background-color: #114F99;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    font-size: 10px;
                }
                QPushButton:hover {
                    background-color: #0B2249;
                }
            """)
            self.change_btn.clicked.connect(self.change_avatar)
            layout.addWidget(self.change_btn)

        # Имя пользователя
        self.name_label = QLabel(f"{self.user_surname}\n{self.user_name}")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setStyleSheet("""
            font-family: 'Anonymous Pro';
            font-size: 12px;
            font-weight: bold;
            color: #1A2C3E;
        """)
        layout.addWidget(self.name_label)

    def create_default_avatar(self):
        """Создание аватарки по умолчанию с инициалами"""
        pixmap = QPixmap(self.size, self.size)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Рисуем круг
        painter.setBrush(QBrush(QColor("#114F99")))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(0, 0, self.size, self.size)

        # Рисуем инициалы
        painter.setPen(QColor("white"))
        font = QFont("Arial", self.size // 3, QFont.Weight.Bold)
        painter.setFont(font)

        initials = f"{self.user_surname[0] if self.user_surname else ''}{self.user_name[0] if self.user_name else ''}"
        if not initials:
            initials = "👤"

        painter.drawText(self.avatar_container.rect(), Qt.AlignmentFlag.AlignCenter, initials)
        painter.end()

        return pixmap

    def load_avatar(self):
        """Загрузка аватарки из файла"""
        # TODO: Загружать аватарку из БД
        # avatar_path = get_user_avatar(self.user_id)
        avatar_path = None

        if avatar_path and os.path.exists(avatar_path):
            self.current_avatar_path = avatar_path
            pixmap = QPixmap(avatar_path)
            scaled_pixmap = pixmap.scaled(self.size, self.size, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                          Qt.TransformationMode.SmoothTransformation)

            # Обрезаем до круга
            final_pixmap = QPixmap(self.size, self.size)
            final_pixmap.fill(Qt.GlobalColor.transparent)
            painter = QPainter(final_pixmap)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setBrush(QBrush(scaled_pixmap))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(0, 0, self.size, self.size)
            painter.end()

            self.avatar_container.setPixmap(final_pixmap)
        else:
            self.avatar_container.setPixmap(self.default_icon)

    def change_avatar(self):
        """Смена аватарки"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите аватарку", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )

        if file_path:
            try:
                # Копируем файл в папку с аватарками
                avatars_dir = Path("data/avatars")
                avatars_dir.mkdir(exist_ok=True)

                ext = os.path.splitext(file_path)[1]
                new_path = avatars_dir / f"user_{self.user_id}{ext}"

                # Копируем файл
                import shutil
                shutil.copy2(file_path, new_path)

                self.current_avatar_path = str(new_path)

                # TODO: Сохранять путь в БД
                # save_user_avatar(self.user_id, str(new_path))

                self.load_avatar()
                self.avatar_changed.emit(str(new_path))

                QMessageBox.information(self, "Успех", "Аватарка успешно обновлена!")

            except Exception as e:
                QMessageBox.warning(self, "Ошибка", f"Не удалось сохранить аватарку: {str(e)}")