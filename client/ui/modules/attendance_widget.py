"""Виджет пропускной системы для генерации QR-кода"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox, QMessageBox, QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from datetime import datetime
import base64

from client.api_client import api_client


class AttendanceWidget(QWidget):
    """Виджет для генерации QR-кода для входа в школу"""

    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка пользовательского интерфейса"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        title = QLabel("Пропускная система")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E; font-family: 'Anonymous Pro';")
        layout.addWidget(title)

        qr_group = QGroupBox("Мой QR-код для входа в школу")
        qr_group.setStyleSheet(self._group_style())
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.generate_qr_btn = QPushButton("Сгенерировать QR-код")
        self.generate_qr_btn.setFixedSize(250, 45)
        self.generate_qr_btn.setStyleSheet(self._button_style())
        self.generate_qr_btn.clicked.connect(self._generate_qr)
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

    def _generate_qr(self) -> None:
        """Генерация QR-кода для пропускной системы"""
        try:
            self.qr_label.setText("Генерация...")
            QApplication.processEvents()

            qr_result = api_client.generate_qr("attendance")
            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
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
            print(f"QR generation error: {e}")
            self.qr_label.setText("Ошибка")
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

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

    def _button_style(self) -> str:
        """Стиль для кнопки"""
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