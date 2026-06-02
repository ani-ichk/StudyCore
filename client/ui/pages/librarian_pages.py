"""Главное окно для библиотекаря - работа только через API"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QLineEdit, QGroupBox, QFormLayout, QDialog, QDialogButtonBox,
    QComboBox, QDateEdit, QTabWidget, QCheckBox, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor
from datetime import datetime

from client.api_client import api_client
from client.ui.base_window import BaseMainWindow


class IssueBookDialog(QDialog):
    def __init__(self, books_list, student_info, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Выдача книги")
        self.setFixedSize(400, 380)
        self.books_list = books_list
        self.student_info = student_info
        self.setup_ui()

    def setup_ui(self):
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

    def get_data(self):
        return {
            'book_id': self.book_combo.currentData(),
            'book_title': self.book_combo.currentText().split(" (")[0],
            'deadline': self.deadline_date.date().toPyDate().isoformat()
        }

    def _group_style(self):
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
    def __init__(self, active_loans, student_info, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Возврат книги")
        self.setFixedSize(400, 300)
        self.active_loans = active_loans
        self.student_info = student_info
        self.setup_ui()

    def setup_ui(self):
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

    def get_data(self):
        return {'loan_id': self.loan_combo.currentData(), 'loan_info': self.loan_combo.currentText()}

    def _group_style(self):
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
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление книги")
        self.setFixedSize(450, 350)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)

        self.title_edit = QLineEdit()
        self.author_edit = QLineEdit()
        self.isbn_edit = QLineEdit()
        self.year_edit = QLineEdit()
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 100)
        self.quantity_spin.setValue(1)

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

    def get_data(self):
        return {
            'title': self.title_edit.text(),
            'author': self.author_edit.text(),
            'year': self.year_edit.text(),
            'isbn': self.isbn_edit.text(),
            'quantity_total': self.quantity_spin.value()
        }


class LibrarianMainWindow(BaseMainWindow):
    role_changed = pyqtSignal(str)

    def __init__(self, user_id, user_name, user_surname, current_role="librarian", available_roles=None, email="", phone=""):
        if available_roles is None:
            available_roles = ["librarian"]
        self.current_student = None
        super().__init__(user_id, user_name, user_surname, current_role, available_roles, email, phone)
        self.role_changed.connect(self.switch_role)
        self.create_pages()

    def switch_role(self, new_role):
        print(f"LibrarianMainWindow: передаем сигнал смены роли на {new_role}")
        self.role_changed.emit(new_role)

    def create_side_menu(self):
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

        menu_items = [
            ("📖 Выдача/возврат", 0),
            ("🚪 Пропускная система", 1),
            ("📚 Каталог книг", 2),
            ("⏰ Должники", 3),
            ("⚙️ Настройки", 4),
            ("👤 Мой профиль", 5)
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

    def create_pages(self):
        self.pages = {
            0: self.create_service_page(),
            1: self.create_attendance_page(),
            2: self.create_catalog_page(),
            3: self.create_overdue_page(),
            4: self.create_settings_page(),
            5: self.create_profile_page(),
        }
        for w in self.pages.values():
            self.content_stack.addWidget(w)

    def switch_page(self, index):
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

    # ==================== 0. ТЕРМИНАЛ ВЫДАЧИ/ВОЗВРАТА ====================
    def create_service_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📖 Выдача / Возврат книг")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        # Поиск ученика
        search_group = QGroupBox("Поиск ученика")
        search_group.setStyleSheet(self._group_style())
        search_layout = QHBoxLayout(search_group)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите ID, логин или ФИО ученика")
        self.search_input.setStyleSheet("border: 1px solid #D1D1D6; border-radius: 8px; padding: 10px;")
        search_layout.addWidget(self.search_input)

        search_btn = QPushButton("🔍 Найти")
        search_btn.setStyleSheet(self._button_style_primary())
        search_btn.clicked.connect(self.find_student)
        search_layout.addWidget(search_btn)

        layout.addWidget(search_group)

        # Информация об ученике
        self.student_info_group = QGroupBox("Информация об ученике")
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
        info_layout.addWidget(self.books_loans_label)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)

        self.issue_btn = QPushButton("📖 Выдать книгу")
        self.issue_btn.setStyleSheet(self._button_style_success())
        self.issue_btn.clicked.connect(self.issue_book)
        actions_layout.addWidget(self.issue_btn)

        self.return_btn = QPushButton("🔄 Вернуть книгу")
        self.return_btn.setStyleSheet(self._button_style_primary())
        self.return_btn.clicked.connect(self.return_book)
        actions_layout.addWidget(self.return_btn)

        info_layout.addLayout(actions_layout)

        layout.addWidget(self.student_info_group)
        layout.addStretch()
        return page

    def find_student(self):
        search_text = self.search_input.text().strip().lower()
        if not search_text:
            QMessageBox.warning(self, "Ошибка", "Введите ID, логин или ФИО ученика")
            return

        users = api_client.get_users()
        students = [u for u in users if "student" in u.get("roles", [])]

        found = None
        for s in students:
            if (search_text == str(s.get("id", "")) or
                search_text == s.get("login", "").lower() or
                search_text in f"{s.get('surname', '')} {s.get('name', '')}".lower()):
                found = s
                break

        if found:
            self.current_student = {
                "id": found["id"],
                "name": found["name"],
                "surname": found["surname"],
                "class": "5А",
                "login": found["login"]
            }
            self.student_name_label.setText(f"{found['surname']} {found['name']}")
            self.student_class_label.setText(f"Класс: 5А")

            # Загружаем книги на руках
            my_books = api_client.get_my_books(found["id"])
            if my_books:
                books_text = "📚 Книги на руках:\n"
                for loan in my_books:
                    books_text += f"   • {loan.get('book_title', '')} (до {loan.get('deadline', '')})\n"
                self.books_loans_label.setText(books_text)
            else:
                self.books_loans_label.setText("📚 Нет книг на руках")

            self.student_info_group.setVisible(True)
            self.search_input.setText(f"{found['surname']} {found['name']}")
        else:
            QMessageBox.warning(self, "Ошибка", "Ученик не найден")
            self.student_info_group.setVisible(False)

    def issue_book(self):
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Сначала найдите ученика")
            return

        books = api_client.get_books()
        available_books = [b for b in books if b.get("quantity_available", 0) > 0]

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
            if api_client.issue_book(data['book_id'], self.current_student['id'], data['deadline']):
                QMessageBox.information(self, "Успех", f"✅ Книга '{data['book_title']}' выдана")
                self.find_student()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось выдать книгу")

    def return_book(self):
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Сначала найдите ученика")
            return

        my_books = api_client.get_my_books(self.current_student["id"])
        if not my_books:
            QMessageBox.warning(self, "Ошибка", f"У ученика нет книг на руках")
            return

        student_info = {
            'name': f"{self.current_student['surname']} {self.current_student['name']}",
            'class': self.current_student['class']
        }

        dialog = ReturnBookDialog(my_books, student_info, self)
        if dialog.exec():
            data = dialog.get_data()
            if api_client.return_book(data['loan_id'], self.current_student["id"]):
                QMessageBox.information(self, "Успех", f"✅ Книга возвращена")
                self.find_student()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось вернуть книгу")

    # ==================== 1. ПРОПУСКНАЯ СИСТЕМА ====================
    def create_attendance_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("🚪 Пропускная система")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        qr_group = QGroupBox("Мой QR-код для входа в школу")
        qr_group.setStyleSheet(self._group_style())
        qr_layout = QVBoxLayout(qr_group)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.generate_qr_btn = QPushButton("🎫 Сгенерировать QR-код")
        self.generate_qr_btn.setFixedSize(250, 45)
        self.generate_qr_btn.setStyleSheet(self._button_style_success())
        self.generate_qr_btn.clicked.connect(self.generate_qr)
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

    def generate_qr(self):
        try:
            import base64
            from PyQt6.QtGui import QPixmap
            qr_result = api_client.generate_qr("attendance")
            if qr_result and qr_result.get("image_base64"):
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(qr_result['image_base64']), "PNG")
                scaled = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio)
                self.qr_label.setPixmap(scaled)
                self.qr_label.setText("")
                QMessageBox.information(self, "Успех", f"QR-код сгенерирован!\nДействителен до: {qr_result.get('expires_at', '')}")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    # ==================== 2. КАТАЛОГ КНИГ ====================
    def create_catalog_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("📚 Каталог книг")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        add_btn = QPushButton("+ Добавить книгу")
        add_btn.setStyleSheet(self._button_style_success())
        add_btn.clicked.connect(self.add_book)
        layout.addWidget(add_btn)

        self.catalog_table = QTableWidget()
        self.catalog_table.setColumnCount(5)
        self.catalog_table.setHorizontalHeaderLabels(["ID", "Название", "Автор", "Всего", "Доступно"])
        self.catalog_table.setStyleSheet(self._table_style())
        self.catalog_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.catalog_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.catalog_table)

        self.load_catalog()
        return page

    def load_catalog(self):
        books = api_client.get_books()
        self.catalog_table.setRowCount(len(books))
        for i, b in enumerate(books):
            self.catalog_table.setItem(i, 0, QTableWidgetItem(str(b.get("id", ""))))
            self.catalog_table.setItem(i, 1, QTableWidgetItem(b.get("title", "")))
            self.catalog_table.setItem(i, 2, QTableWidgetItem(b.get("author", "")))
            self.catalog_table.setItem(i, 3, QTableWidgetItem(str(b.get("quantity_total", 0))))
            available_item = QTableWidgetItem(str(b.get("quantity_available", 0)))
            if b.get("quantity_available", 0) == 0:
                available_item.setForeground(QColor("#DC3545"))
            elif b.get("quantity_available", 0) <= 2:
                available_item.setForeground(QColor("#FFA500"))
            else:
                available_item.setForeground(QColor("#28A745"))
            self.catalog_table.setItem(i, 4, available_item)

    def add_book(self):
        dialog = AddBookDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            if not data['title'] or not data['author']:
                QMessageBox.warning(self, "Ошибка", "Заполните название и автора")
                return
            # TODO: API для добавления книги
            QMessageBox.information(self, "Успех", f"Книга '{data['title']}' добавлена!\n⚠️ Функция в разработке")

    # ==================== 3. ДОЛЖНИКИ ====================
    def create_overdue_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("⏰ Должники")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        self.overdue_table = QTableWidget()
        self.overdue_table.setColumnCount(5)
        self.overdue_table.setHorizontalHeaderLabels(["Книга", "Читатель", "Класс", "Дата выдачи", "Срок"])
        self.overdue_table.setStyleSheet(self._table_style())
        self.overdue_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.overdue_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.overdue_table)

        self.load_overdue()
        return page

    def load_overdue(self):
        # TODO: API для получения должников
        self.overdue_table.setRowCount(0)

    # ==================== 4. НАСТРОЙКИ ====================
    def create_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("⚙️ Настройки")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1A2C3E;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        notif_tab = QWidget()
        notif_layout = QVBoxLayout(notif_tab)

        notif_group = QGroupBox("Типы уведомлений")
        notif_group.setStyleSheet(self._group_style())
        notif_group_layout = QVBoxLayout(notif_group)

        self.notif_loans = QCheckBox("📚 О выдаче/возврате книг")
        self.notif_overdue = QCheckBox("⏰ О просроченных книгах")
        self.notif_new_books = QCheckBox("✨ О новых поступлениях")

        self.notif_loans.setChecked(True)
        self.notif_overdue.setChecked(True)
        self.notif_new_books.setChecked(True)

        notif_group_layout.addWidget(self.notif_loans)
        notif_group_layout.addWidget(self.notif_overdue)
        notif_group_layout.addWidget(self.notif_new_books)

        notif_layout.addWidget(notif_group)
        notif_layout.addStretch()
        tabs.addTab(notif_tab, "🔔 Уведомления")

        layout.addWidget(tabs)

        save_btn = QPushButton("💾 Сохранить настройки")
        save_btn.setStyleSheet(self._button_style_success())
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        return page

    def save_settings(self):
        QMessageBox.information(self, "Успех", "Настройки сохранены!")

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================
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

    def _tab_style(self):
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

    def _button_style_primary(self):
        return """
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
        """

    def _button_style_success(self):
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