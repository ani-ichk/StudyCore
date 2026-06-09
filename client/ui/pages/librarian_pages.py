"""Главное окно для библиотекаря - работа только через API"""

from datetime import datetime
from pathlib import Path
import base64

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QLineEdit, QGroupBox, QFormLayout, QDialog, QDialogButtonBox,
    QComboBox, QDateEdit, QTabWidget, QCheckBox, QFileDialog,
    QSpinBox, QInputDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor, QPixmap

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow
from client.ui.modules import MealWidget, NotificationsWidget, SettingsWidget
from client.ui.modules.qrpopup import QRPopup, QRScannerConfig


class IssueBookDialog(QDialog):
    """Диалог выдачи книги"""

    def __init__(self, books_list: list, student_info: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Выдача книги")
        self.setFixedSize(450, 400)
        self.books_list = books_list
        self.student_info = student_info
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        info_group = QGroupBox("Информация об ученике")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)
        info_layout.addRow("ФИО:", QLabel(self.student_info['name']))
        info_layout.addRow("Класс:", QLabel(self.student_info['class']))
        layout.addWidget(info_group)

        book_group = QGroupBox("Выбор книги")
        book_group.setStyleSheet(self._group_style())
        book_layout = QFormLayout(book_group)

        self.book_combo = QComboBox()
        for b in self.books_list:
            self.book_combo.addItem(f"{b['title']} ({b['available']} экз.)", b['id'])

        self.deadline_date = QDateEdit()
        self.deadline_date.setDate(QDate.currentDate().addDays(14))
        self.deadline_date.setCalendarPopup(True)

        book_layout.addRow("Книга:", self.book_combo)
        book_layout.addRow("Срок возврата:", self.deadline_date)

        layout.addWidget(book_group)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setStyleSheet("background-color: #6C7A8A; color: white; border-radius: 8px; padding: 10px;")
        cancel_btn.clicked.connect(self.reject)

        issue_btn = QPushButton("Выдать книгу")
        issue_btn.setStyleSheet("background-color: #28A745; color: white; border-radius: 8px; padding: 10px; font-weight: bold;")
        issue_btn.clicked.connect(self.accept)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(issue_btn)
        layout.addLayout(btn_layout)

    def get_data(self) -> dict:
        return {
            'book_id': self.book_combo.currentData(),
            'book_title': self.book_combo.currentText().split(" (")[0],
            'deadline': self.deadline_date.date().toPyDate().isoformat()
        }

    def _group_style(self) -> str:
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


class ReturnBookDialog(QDialog):
    """Диалог возврата книги"""

    def __init__(self, active_loans: list, student_info: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Возврат книги")
        self.setFixedSize(450, 350)
        self.active_loans = active_loans
        self.student_info = student_info
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        info_group = QGroupBox("Информация об ученике")
        info_group.setStyleSheet(self._group_style())
        info_layout = QFormLayout(info_group)
        info_layout.addRow("ФИО:", QLabel(self.student_info['name']))
        info_layout.addRow("Класс:", QLabel(self.student_info['class']))
        layout.addWidget(info_group)

        return_group = QGroupBox("Выбор книги для возврата")
        return_group.setStyleSheet(self._group_style())
        return_layout = QFormLayout(return_group)

        self.loan_combo = QComboBox()
        for l in self.active_loans:
            self.loan_combo.addItem(f"{l['book_title']} (до {l['deadline']})", l['id'])

        return_layout.addRow("Книга:", self.loan_combo)

        layout.addWidget(return_group)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setStyleSheet("background-color: #6C7A8A; color: white; border-radius: 8px; padding: 10px;")
        cancel_btn.clicked.connect(self.reject)

        return_btn = QPushButton("Вернуть книгу")
        return_btn.setStyleSheet("background-color: #114F99; color: white; border-radius: 8px; padding: 10px; font-weight: bold;")
        return_btn.clicked.connect(self.accept)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(return_btn)
        layout.addLayout(btn_layout)

    def get_data(self) -> dict:
        return {'loan_id': self.loan_combo.currentData()}

    def _group_style(self) -> str:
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


class AddBookDialog(QDialog):
    """Диалог добавления/редактирования книги"""

    def __init__(self, parent=None, book_data: dict = None):
        super().__init__(parent)
        self.book_data = book_data
        self.is_edit = book_data is not None
        self.setWindowTitle("Редактирование книги" if self.is_edit else "Добавление книги")
        self.setFixedSize(500, 450)
        self._setup_ui()
        if self.is_edit:
            self._load_book_data()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Название книги")
        self.title_edit.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 10px;")

        self.author_edit = QLineEdit()
        self.author_edit.setPlaceholderText("Автор")
        self.author_edit.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 10px;")

        self.isbn_edit = QLineEdit()
        self.isbn_edit.setPlaceholderText("ISBN (необязательно)")
        self.isbn_edit.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 10px;")

        self.year_edit = QLineEdit()
        self.year_edit.setPlaceholderText("Год издания")
        self.year_edit.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 10px;")

        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 100)
        self.quantity_spin.setValue(1)
        self.quantity_spin.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 5px;")

        form_layout.addRow("Название:", self.title_edit)
        form_layout.addRow("Автор:", self.author_edit)
        form_layout.addRow("Год:", self.year_edit)
        form_layout.addRow("ISBN:", self.isbn_edit)
        form_layout.addRow("Количество:", self.quantity_spin)

        layout.addWidget(form_widget)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _load_book_data(self) -> None:
        if self.book_data:
            self.title_edit.setText(self.book_data.get("title", ""))
            self.author_edit.setText(self.book_data.get("author", ""))
            self.year_edit.setText(str(self.book_data.get("year", "")))
            self.isbn_edit.setText(self.book_data.get("isbn", ""))
            self.quantity_spin.setValue(self.book_data.get("quantity_total", 1))

    def get_data(self) -> dict:
        return {
            'title': self.title_edit.text().strip(),
            'author': self.author_edit.text().strip(),
            'year': self.year_edit.text().strip(),
            'isbn': self.isbn_edit.text().strip() or None,
            'quantity_total': self.quantity_spin.value()
        }


class LibrarianMainWindow(BaseMainWindow):
    """Главное окно библиотекаря"""

    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="librarian",
                 available_roles=None, email="", phone="", patronymic=""):
        if available_roles is None:
            available_roles = ["librarian"]

        self.current_student = None
        self.all_books = []
        self.all_students = []
        self.scanner = None
        self.meal_widget = None
        self.notifications_widget = None

        super().__init__(user_id, user_name, user_surname, current_role,
                        available_roles, email, phone, patronymic)

        self.role_changed.connect(self._switch_role)
        self._create_pages()
        self._load_all_students()

    def _switch_role(self, new_role: str) -> None:
        print(f"LibrarianMainWindow: смена роли на {new_role}")
        self.role_changed.emit(new_role)

    def _load_all_students(self) -> None:
        try:
            users = api_client.get_users()
            self.all_students = [u for u in users if "student" in u.get("roles", [])]
            self._load_students_table()

            if not self.all_students:
                self.students_table.setRowCount(1)
                self.students_table.setItem(0, 1, QTableWidgetItem("Нет учеников"))
        except Exception as e:
            print(f"Load students error: {e}")
            self.students_table.setRowCount(1)
            self.students_table.setItem(0, 1, QTableWidgetItem("Ошибка загрузки"))

    def _load_students_table(self) -> None:
        self.students_table.setRowCount(len(self.all_students))
        for i, student in enumerate(self.all_students):
            student_class = "Не указан"
            try:
                student_info = api_client.get_student_info(student["id"])
                if student_info:
                    student_class = student_info.get('class_name', 'Не указан')
            except:
                pass

            self.students_table.setItem(i, 0, QTableWidgetItem(str(student.get("id", ""))))
            self.students_table.setItem(i, 1, QTableWidgetItem(f"{student.get('surname', '')} {student.get('name', '')}"))
            self.students_table.setItem(i, 2, QTableWidgetItem(student_class))
            self.students_table.setItem(i, 3, QTableWidgetItem(student.get("login", "")))

    def create_side_menu(self) -> QFrame:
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

        # ПРАВИЛЬНЫЙ ПОРЯДОК ПУНКТОВ МЕНЮ
        menu_items = [
            ("Пропускная система", 0),
            ("Выдача/возврат", 1),
            ("Каталог книг", 2),
            ("Должники", 3),
            ("Питание", 4),
            ("Уведомления", 5),
            ("Настройки", 6),
            ("Мой профиль", 7)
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

    def _create_pages(self) -> None:
        """Создание всех страниц в правильном порядке"""
        self.pages = {
            0: self._create_attendance_page(),      # Пропускная система
            1: self._create_service_page(),          # Выдача/возврат
            2: self._create_catalog_page(),          # Каталог книг
            3: self._create_overdue_page(),          # Должники
            4: self._create_meal_page(),              # Питание
            5: self._create_notifications_page(),     # Уведомления
            6: self._create_settings_page(),          # Настройки
            7: self.create_profile_page(),            # Мой профиль (из base_window)
        }
        for widget in self.pages.values():
            self.content_stack.addWidget(widget)

    def switch_page(self, index: int) -> None:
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

            if index == 1:
                self._load_all_students()
            elif index == 2:
                self._load_catalog()
            elif index == 3:
                self._load_overdue()
            elif index == 4 and self.meal_widget:
                self.meal_widget.load_data()
            elif index == 5 and self.notifications_widget:
                self.notifications_widget.load_notifications()

    # ==================== 0. ПРОПУСКНАЯ СИСТЕМА ====================

    def _create_attendance_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 10, 25, 25)
        layout.setSpacing(15)

        title = QLabel("Пропускная система")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        qr_group = QGroupBox("Мой QR-код для входа в школу")
        qr_group.setStyleSheet(self._group_style())
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.generate_qr_btn = QPushButton("Сгенерировать QR-код")
        self.generate_qr_btn.setFixedSize(250, 45)
        self.generate_qr_btn.setStyleSheet(self._button_style("success"))
        self.generate_qr_btn.clicked.connect(self._generate_qr)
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

    def _generate_qr(self) -> None:
        try:
            self.qr_label.setText("Генерация...")
            qr_result = api_client.generate_qr("attendance")
            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio)
                self.qr_label.setPixmap(scaled)
                self.qr_label.setText("")
                QMessageBox.information(self, "Успех", "QR-код сгенерирован!")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 1. ВЫДАЧА/ВОЗВРАТ ====================

    def _create_service_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 10, 25, 25)
        layout.setSpacing(15)

        title = QLabel("Выдача и возврат книг")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        search_group = QGroupBox("Поиск ученика")
        search_group.setStyleSheet(self._group_style())
        search_layout = QHBoxLayout(search_group)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите ID, логин или ФИО ученика")
        self.search_input.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 10px;")
        self.search_input.textChanged.connect(self._search_students)
        search_layout.addWidget(self.search_input)

        scan_qr_btn = QPushButton("QR")
        scan_qr_btn.setFixedSize(70, 40)
        scan_qr_btn.setStyleSheet("background-color: #66001F; color: white; border-radius: 8px;")
        scan_qr_btn.clicked.connect(self._scan_student_qr)
        search_layout.addWidget(scan_qr_btn)

        layout.addWidget(search_group)

        students_title = QLabel("Список учеников")
        students_title.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 5px;")
        layout.addWidget(students_title)

        self.students_table = QTableWidget()
        self.students_table.setColumnCount(4)
        self.students_table.setHorizontalHeaderLabels(["ID", "ФИО", "Класс", "Логин"])
        self.students_table.setStyleSheet(self._table_style())
        self.students_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.students_table.itemClicked.connect(self._on_student_selected)
        self._setup_fixed_table(self.students_table, [50, 200, 100, 120], 300)
        layout.addWidget(self.students_table)

        self.student_info_group = QGroupBox("👤 Информация об ученике")
        self.student_info_group.setStyleSheet(self._group_style())
        self.student_info_group.setVisible(False)
        info_layout = QVBoxLayout(self.student_info_group)

        self.student_name_label = QLabel()
        self.student_name_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        info_layout.addWidget(self.student_name_label)

        self.student_class_label = QLabel()
        self.student_class_label.setStyleSheet("font-size: 14px; color: #6C7A8A;")
        info_layout.addWidget(self.student_class_label)

        self.books_loans_label = QLabel()
        self.books_loans_label.setStyleSheet("font-size: 13px; margin-top: 10px;")
        self.books_loans_label.setWordWrap(True)
        info_layout.addWidget(self.books_loans_label)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)

        self.issue_btn = QPushButton("Выдать книгу")
        self.issue_btn.setFixedSize(180, 45)
        self.issue_btn.setStyleSheet(self._button_style("success"))
        self.issue_btn.clicked.connect(self._issue_book)
        actions_layout.addWidget(self.issue_btn)

        self.return_btn = QPushButton("Вернуть книгу")
        self.return_btn.setFixedSize(180, 45)
        self.return_btn.setStyleSheet(self._button_style("primary"))
        self.return_btn.clicked.connect(self._return_book)
        actions_layout.addWidget(self.return_btn)

        info_layout.addLayout(actions_layout)
        layout.addWidget(self.student_info_group)
        layout.addStretch()

        return page

    def _on_student_selected(self, item) -> None:
        row = item.row()
        student_id = int(self.students_table.item(row, 0).text())
        student_name = self.students_table.item(row, 1).text()
        student_class = self.students_table.item(row, 2).text()

        student = next((s for s in self.all_students if s.get("id") == student_id), None)

        if student:
            self.current_student = {
                "id": student_id,
                "name": student.get("name", ""),
                "surname": student.get("surname", ""),
                "class": student_class,
                "login": student.get("login", "")
            }

            self.student_name_label.setText(f"{self.current_student['surname']} {self.current_student['name']}")
            self.student_class_label.setText(f"Класс: {student_class}")

            my_books = api_client.get_my_books(student_id)
            if my_books:
                books_text = "Книги на руках:\n"
                for loan in my_books:
                    books_text += f"   • {loan.get('book_title', '')} (до {loan.get('deadline', '')})\n"
                self.books_loans_label.setText(books_text)
            else:
                self.books_loans_label.setText("Нет книг на руках")

            self.student_info_group.setVisible(True)
            self.search_input.setText(f"{student.get('surname', '')} {student.get('name', '')}")

    def _search_students(self) -> None:
        search_text = self.search_input.text().strip().lower()

        if not search_text:
            self._load_students_table()
            return

        filtered = []
        for student in self.all_students:
            full_name = f"{student.get('surname', '')} {student.get('name', '')}".lower()
            login = student.get("login", "").lower()
            student_id = str(student.get("id", ""))

            if search_text in full_name or search_text in login or search_text == student_id:
                filtered.append(student)

        self.students_table.setRowCount(len(filtered))
        for i, student in enumerate(filtered):
            student_class = "Не указан"
            try:
                student_info = api_client.get_student_info(student["id"])
                if student_info:
                    student_class = student_info.get('class_name', 'Не указан')
            except:
                pass

            self.students_table.setItem(i, 0, QTableWidgetItem(str(student.get("id", ""))))
            self.students_table.setItem(i, 1, QTableWidgetItem(f"{student.get('surname', '')} {student.get('name', '')}"))
            self.students_table.setItem(i, 2, QTableWidgetItem(student_class))
            self.students_table.setItem(i, 3, QTableWidgetItem(student.get("login", "")))

    def _scan_student_qr(self) -> None:
        try:
            config = QRScannerConfig(
                base_url=api_client.base_url,
                scan_path="/qrcode/scan",
                camera_index=0,
                frame_interval_ms=30,
                close_after_result=True,
                api_key=api_client.access_token
            )
            self.scanner = QRPopup(config)
            self.scanner.scanned.connect(self._on_student_qr_scanned)
            self.scanner.error.connect(lambda e: QMessageBox.warning(self, "Ошибка", e))
            self.scanner.show()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _on_student_qr_scanned(self, result: dict) -> None:
        if result and result.get("success"):
            user = result.get("user", {})
            user_id = user.get("id")

            for i, student in enumerate(self.all_students):
                if student.get("id") == user_id:
                    self.students_table.selectRow(i)
                    self._on_student_selected(self.students_table.item(i, 0))
                    break

    def _issue_book(self) -> None:
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Сначала выберите ученика")
            return

        books = api_client.get_books()
        available_books = []
        for b in books:
            if b.get("quantity_available", 0) > 0:
                available_books.append({
                    'id': b.get("id"),
                    'title': b.get("title"),
                    'available': b.get("quantity_available", 0)
                })

        if not available_books:
            QMessageBox.warning(self, "Ошибка", "Нет доступных книг для выдачи")
            return

        student_info = {
            'name': f"{self.current_student['surname']} {self.current_student['name']}",
            'class': self.current_student['class']
        }

        dialog = IssueBookDialog(available_books, student_info, self)
        if dialog.exec():
            data = dialog.get_data()
            result = api_client.issue_book(data['book_id'], self.current_student['id'], data['deadline'])
            if result:
                QMessageBox.information(self, "Успех", f"Книга '{data['book_title']}' выдана")
                self._load_all_students()
                self._load_catalog()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось выдать книгу")

    def _return_book(self) -> None:
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Сначала выберите ученика")
            return

        my_books = api_client.get_my_books(self.current_student["id"])
        if not my_books:
            QMessageBox.warning(self, "Ошибка", "У ученика нет книг на руках")
            return

        student_info = {
            'name': f"{self.current_student['surname']} {self.current_student['name']}",
            'class': self.current_student['class']
        }

        dialog = ReturnBookDialog(my_books, student_info, self)
        if dialog.exec():
            data = dialog.get_data()
            if api_client.return_book(data['loan_id']):
                QMessageBox.information(self, "Успех", "Книга возвращена")
                self._load_all_students()
                self._load_catalog()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось вернуть книгу")

    # ==================== 2. КАТАЛОГ КНИГ ====================

    def _create_catalog_page(self) -> QWidget:
        """Страница каталога книг"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        title = QLabel("Каталог книг")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E; margin-bottom: 5px;")
        layout.addWidget(title)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(10)
        add_btn = QPushButton("Добавить книгу")
        add_btn.setFixedSize(150, 35)
        add_btn.setStyleSheet(self._button_style("success"))
        add_btn.clicked.connect(self._add_book)
        actions_layout.addWidget(add_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(120, 35)
        refresh_btn.setStyleSheet(self._button_style("primary"))
        refresh_btn.clicked.connect(self._load_catalog)
        actions_layout.addWidget(refresh_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        self.catalog_table = QTableWidget()
        self.catalog_table.setColumnCount(6)
        self.catalog_table.setHorizontalHeaderLabels(["ID", "Название", "Автор", "Год", "Всего", "Доступно"])
        self.catalog_table.setStyleSheet(self._table_style())
        self.catalog_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        # Устанавливаем высоту таблицы
        self.catalog_table.setMinimumHeight(400)
        self.catalog_table.setMaximumHeight(500)

        # Настройка ширины колонок
        column_widths = [50, 250, 180, 70, 70, 80]
        for col, width in enumerate(column_widths):
            self.catalog_table.setColumnWidth(col, width)

        self.catalog_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.catalog_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.catalog_table.setAlternatingRowColors(True)
        self.catalog_table.verticalHeader().setVisible(False)
        self.catalog_table.horizontalHeader().setStretchLastSection(False)

        layout.addWidget(self.catalog_table)

        edit_delete_layout = QHBoxLayout()
        edit_delete_layout.setSpacing(10)
        edit_btn = QPushButton("Редактировать книгу")
        edit_btn.setFixedSize(160, 35)
        edit_btn.setStyleSheet(self._button_style("primary"))
        edit_btn.clicked.connect(self._edit_book)
        edit_delete_layout.addWidget(edit_btn)

        delete_btn = QPushButton("Удалить книгу")
        delete_btn.setFixedSize(150, 35)
        delete_btn.setStyleSheet(self._button_style("danger"))
        delete_btn.clicked.connect(self._delete_book)
        edit_delete_layout.addWidget(delete_btn)

        edit_delete_layout.addStretch()
        layout.addLayout(edit_delete_layout)

        self._load_catalog()
        return page

    def _create_overdue_page(self) -> QWidget:
        """Страница должников"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        title = QLabel("Должники")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E; margin-bottom: 5px;")
        layout.addWidget(title)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(120, 35)
        refresh_btn.setStyleSheet(self._button_style("primary"))
        refresh_btn.clicked.connect(self._load_overdue)
        layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

        self.overdue_table = QTableWidget()
        self.overdue_table.setColumnCount(6)
        self.overdue_table.setHorizontalHeaderLabels(["Книга", "Читатель", "Класс", "Дата выдачи", "Срок", "Просрочка"])
        self.overdue_table.setStyleSheet(self._table_style())

        # Устанавливаем высоту таблицы
        self.overdue_table.setMinimumHeight(400)
        self.overdue_table.setMaximumHeight(500)

        # Настройка ширины колонок
        column_widths = [200, 150, 100, 100, 100, 100]
        for col, width in enumerate(column_widths):
            self.overdue_table.setColumnWidth(col, width)

        self.overdue_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.overdue_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.overdue_table.setAlternatingRowColors(True)
        self.overdue_table.verticalHeader().setVisible(False)
        self.overdue_table.horizontalHeader().setStretchLastSection(False)

        layout.addWidget(self.overdue_table)

        self._load_overdue()
        return page

    def _load_catalog(self) -> None:
        try:
            books = api_client.get_books()
            self.all_books = books
            self.catalog_table.setRowCount(len(books))
            for i, b in enumerate(books):
                self.catalog_table.setItem(i, 0, QTableWidgetItem(str(b.get("id", ""))))
                self.catalog_table.setItem(i, 1, QTableWidgetItem(b.get("title", "")))
                self.catalog_table.setItem(i, 2, QTableWidgetItem(b.get("author", "")))
                self.catalog_table.setItem(i, 3, QTableWidgetItem(str(b.get("year", "-"))))
                self.catalog_table.setItem(i, 4, QTableWidgetItem(str(b.get("quantity_total", 0))))

                available = b.get("quantity_available", 0)
                available_item = QTableWidgetItem(str(available))
                if available == 0:
                    available_item.setForeground(QColor("#DC3545"))
                elif available <= 2:
                    available_item.setForeground(QColor("#FFA500"))
                else:
                    available_item.setForeground(QColor("#28A745"))
                self.catalog_table.setItem(i, 5, available_item)
        except Exception as e:
            print(f"Load catalog error: {e}")

    def _add_book(self) -> None:
        dialog = AddBookDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            if not data['title'] or not data['author']:
                QMessageBox.warning(self, "Ошибка", "Заполните название и автора")
                return

            result = api_client.add_book(data)
            if result:
                QMessageBox.information(self, "Успех", f"Книга '{data['title']}' добавлена!")
                self._load_catalog()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось добавить книгу")

    def _edit_book(self) -> None:
        selected = self.catalog_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите книгу для редактирования")
            return

        book_id = int(self.catalog_table.item(selected, 0).text())
        book_data = next((b for b in self.all_books if b.get("id") == book_id), None)

        if not book_data:
            QMessageBox.warning(self, "Ошибка", "Книга не найдена")
            return

        dialog = AddBookDialog(self, book_data)
        if dialog.exec():
            data = dialog.get_data()
            result = api_client.update_book(book_id, data) if hasattr(api_client, 'update_book') else None
            if result:
                QMessageBox.information(self, "Успех", f"Книга '{data['title']}' обновлена!")
                self._load_catalog()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось обновить книгу")

    def _delete_book(self) -> None:
        selected = self.catalog_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите книгу для удаления")
            return

        book_id = int(self.catalog_table.item(selected, 0).text())
        book_title = self.catalog_table.item(selected, 1).text()

        reply = QMessageBox.question(self, "Подтверждение", f"🗑️ Удалить книгу '{book_title}'?",
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            result = api_client.delete_book(book_id) if hasattr(api_client, 'delete_book') else None
            if result:
                QMessageBox.information(self, "Успех", f"Книга '{book_title}' удалена!")
                self._load_catalog()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось удалить книгу")

    # ==================== 3. ДОЛЖНИКИ ====================

    def _create_overdue_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 10, 25, 25)
        layout.setSpacing(15)

        title = QLabel("Должники")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(120, 40)
        refresh_btn.setStyleSheet(self._button_style("primary"))
        refresh_btn.clicked.connect(self._load_overdue)
        layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

        self.overdue_table = QTableWidget()
        self.overdue_table.setColumnCount(6)
        self.overdue_table.setHorizontalHeaderLabels(["Книга", "Читатель", "Класс", "Дата выдачи", "Срок", "Просрочка"])
        self.overdue_table.setStyleSheet(self._table_style())
        self._setup_fixed_table(self.overdue_table, [200, 150, 100, 100, 100, 100], 400)
        layout.addWidget(self.overdue_table)

        self._load_overdue()
        return page

    def _load_overdue(self) -> None:
        try:
            users = api_client.get_users()
            overdue_list = []

            for user in users:
                if "student" in user.get("roles", []):
                    books = api_client.get_my_books(user["id"])
                    today = datetime.now().date()

                    for book in books:
                        deadline = book.get("deadline", "")
                        if deadline:
                            try:
                                deadline_date = datetime.fromisoformat(deadline.replace('Z', '+00:00')).date()
                                if deadline_date < today:
                                    overdue_days = (today - deadline_date).days
                                    overdue_list.append({
                                        'book_title': book.get('book_title'),
                                        'user_name': f"{user.get('surname', '')} {user.get('name', '')}",
                                        'class_name': book.get('class_name', '-'),
                                        'issued_at': book.get('issued_at', '')[:10],
                                        'deadline': deadline[:10],
                                        'overdue_days': overdue_days
                                    })
                            except:
                                pass

            self.overdue_table.setRowCount(len(overdue_list))
            for i, item in enumerate(overdue_list):
                self.overdue_table.setItem(i, 0, QTableWidgetItem(item['book_title']))
                self.overdue_table.setItem(i, 1, QTableWidgetItem(item['user_name']))
                self.overdue_table.setItem(i, 2, QTableWidgetItem(item['class_name']))
                self.overdue_table.setItem(i, 3, QTableWidgetItem(item['issued_at']))
                self.overdue_table.setItem(i, 4, QTableWidgetItem(item['deadline']))

                overdue_item = QTableWidgetItem(f"{item['overdue_days']} дн.")
                overdue_item.setForeground(QColor("#DC3545"))
                self.overdue_table.setItem(i, 5, overdue_item)
        except Exception as e:
            print(f"Load overdue error: {e}")

    # ==================== 4. ПИТАНИЕ ====================

    def _create_meal_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 10, 25, 25)
        layout.setSpacing(15)

        title = QLabel("Питание")
        title.setStyleSheet("font-size: 32px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E;")
        layout.addWidget(title)

        self.meal_widget = MealWidget(self.user_id, self)
        layout.addWidget(self.meal_widget)
        return page

    # ==================== 5. УВЕДОМЛЕНИЯ ====================

    def _create_notifications_page(self) -> QWidget:
        """Страница уведомлений"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        title = QLabel("Уведомления")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E; margin-bottom: 5px;")
        layout.addWidget(title)

        self.notifications_widget = NotificationsWidget(self.user_id, self)
        layout.addWidget(self.notifications_widget)
        return page

    # ==================== 6. НАСТРОЙКИ ====================

    def _create_settings_page(self) -> QWidget:
        """Страница настроек (только настройки, без уведомлений)"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        title = QLabel("Настройки")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; font-family: 'Anonymous Pro'; color: #1A2C3E; margin-bottom: 5px;")
        layout.addWidget(title)

        settings_widget = SettingsWidget(self)
        layout.addWidget(settings_widget)
        return page

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

    def _table_style(self) -> str:
        return """
            QTableWidget {
                background-color: white;
                border: 1px solid #E5E9F0;
                border-radius: 12px;
                gridline-color: #E5E9F0;
                font-family: 'Anonymous Pro';
                font-size: 13px;
                alternate-background-color: #F8F9FA;
            }
            QTableWidget::item { padding: 10px; }
            QHeaderView::section {
                background-color: #F8F9FA;
                font-weight: 600;
                padding: 10px;
                border: none;
                border-bottom: 1px solid #E5E9F0;
            }
        """

    def _button_style(self, level: str = "primary") -> str:
        styles = {
            "primary": """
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
            """,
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
            """,
            "danger": """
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
            """,
            "outline": """
                QPushButton {
                    background-color: transparent;
                    color: #114F99;
                    border: 1px solid #114F99;
                    border-radius: 8px;
                    font-family: 'Anonymous Pro';
                    font-size: 13px;
                    padding: 8px 15px;
                }
                QPushButton:hover { background-color: rgba(17, 79, 153, 0.1); }
            """
        }
        return styles.get(level, styles["primary"])

    def _group_style(self) -> str:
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
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """

    def _tab_style(self) -> str:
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

    def _setup_fixed_table(self, table: QTableWidget, column_widths: list, fixed_height: int) -> None:
        table.setFixedHeight(fixed_height)
        table.setMinimumHeight(fixed_height)
        table.setMaximumHeight(fixed_height)

        for col, width in enumerate(column_widths):
            if col < table.columnCount():
                table.setColumnWidth(col, width)

        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setStretchLastSection(False)

        if column_widths:
            table.horizontalHeader().setSectionResizeMode(len(column_widths) - 1, QHeaderView.ResizeMode.Stretch)