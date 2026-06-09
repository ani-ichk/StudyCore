"""Виджет отчетов и документов для завуча и директора"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QComboBox, QFileDialog, QMessageBox, QCheckBox,
    QTabWidget, QInputDialog, QProgressBar, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from datetime import datetime
import csv

from client.api_client import api_client


class ReportsWidget(QWidget):
    """Виджет для формирования отчетов и управления документами"""

    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.selected_documents = {}
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Настройка пользовательского интерфейса"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        title = QLabel("Отчеты и документы")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1A2C3E; font-family: 'Anonymous Pro'; margin-bottom: 0px;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet(self._tab_style())

        # Вкладка Успеваемость
        progress_tab = self._create_progress_tab()
        tabs.addTab(progress_tab, "Успеваемость")

        # Вкладка Посещаемость
        attendance_tab = self._create_attendance_tab()
        tabs.addTab(attendance_tab, "Посещаемость")

        # Вкладка Документы
        documents_tab = self._create_documents_tab()
        tabs.addTab(documents_tab, "Документы")

        layout.addWidget(tabs)

    def _load_subjects_to_combo(self, combo: QComboBox) -> None:
        """Загрузка предметов в выпадающий список"""
        try:
            subjects = api_client.get_subjects()
            combo.clear()
            combo.addItem("Все предметы", "all")
            for subject in subjects:
                combo.addItem(subject.get("name", str(subject.get("id"))), subject.get("id"))
        except Exception as e:
            print(f"Load subjects error: {e}")

    def _create_progress_tab(self) -> QWidget:
        """Создание вкладки отчета по успеваемости"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)

        icon_label = QLabel("Модуль в разработке")
        icon_label.setStyleSheet("font-size: 40px;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)

        title = QLabel("Отчеты по успеваемости находятся в стадии разработки")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1A2C3E;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        description = QLabel("Следите за обновлениями системы.")
        description.setStyleSheet("font-size: 11px; color: #6C7A8A;")
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(description)

        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(30)
        progress.setFixedWidth(200)
        progress.setStyleSheet("""
            QProgressBar {
                border: 1px solid #E5E9F0;
                border-radius: 6px;
                text-align: center;
                background-color: #F8F9FA;
                font-size: 10px;
            }
            QProgressBar::chunk {
                background-color: #114F99;
                border-radius: 6px;
            }
        """)
        layout.addWidget(progress, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()
        return tab

    def _create_attendance_tab(self) -> QWidget:
        """Создание вкладки отчета по посещаемости"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        # Фильтры
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(8)
        filter_layout.setContentsMargins(0, 0, 0, 0)

        filter_layout.addWidget(QLabel("Класс:"))
        self.att_class_combo = QComboBox()
        self.att_class_combo.setMinimumWidth(120)
        self._load_classes_to_combo(self.att_class_combo)
        self.att_class_combo.addItem("Все классы", "all")
        self.att_class_combo.currentIndexChanged.connect(self._load_attendance_report)
        filter_layout.addWidget(self.att_class_combo)

        filter_layout.addWidget(QLabel("Период:"))
        self.att_period_combo = QComboBox()
        self.att_period_combo.setMinimumWidth(120)
        self.att_period_combo.addItems(["Текущая неделя", "Текущий месяц", "Весь год"])
        self.att_period_combo.currentIndexChanged.connect(self._load_attendance_report)
        filter_layout.addWidget(self.att_period_combo)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(100, 32)
        refresh_btn.setStyleSheet(self._button_style("primary"))
        refresh_btn.clicked.connect(self._load_attendance_report)
        filter_layout.addWidget(refresh_btn)

        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        # Таблица
        self.attendance_table = QTableWidget()
        self.attendance_table.setColumnCount(6)
        self.attendance_table.setHorizontalHeaderLabels(
            ["Класс", "Присутствовали", "Отсутствовали", "Всего", "% посещаемости", "Посещений"]
        )
        self.attendance_table.setStyleSheet(self._table_style())
        self.attendance_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.attendance_table.setMinimumHeight(350)

        self.attendance_table.setColumnWidth(0, 120)
        self.attendance_table.setColumnWidth(1, 110)
        self.attendance_table.setColumnWidth(2, 110)
        self.attendance_table.setColumnWidth(3, 80)
        self.attendance_table.setColumnWidth(4, 120)
        self.attendance_table.setColumnWidth(5, 110)

        self.attendance_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.attendance_table)

        # Кнопка экспорта
        export_btn = QPushButton("Экспортировать посещаемость (CSV)")
        export_btn.setFixedSize(220, 36)
        export_btn.setStyleSheet(self._button_style("success"))
        export_btn.clicked.connect(self._export_attendance_report)
        layout.addWidget(export_btn, alignment=Qt.AlignmentFlag.AlignRight)

        self._load_attendance_report()
        return tab

    def _create_documents_tab(self) -> QWidget:
        """Создание вкладки документов"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # Таблица документов
        self.documents_table = QTableWidget()
        self.documents_table.setColumnCount(5)
        self.documents_table.setHorizontalHeaderLabels(["", "ID", "Название", "Тип", "Дата загрузки"])
        self.documents_table.setStyleSheet(self._table_style())
        self.documents_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.documents_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.documents_table.setMinimumHeight(400)
        self.documents_table.setAlternatingRowColors(True)

        self.documents_table.setColumnWidth(0, 45)
        self.documents_table.setColumnWidth(1, 50)
        self.documents_table.setColumnWidth(2, 380)
        self.documents_table.setColumnWidth(3, 100)
        self.documents_table.setColumnWidth(4, 150)

        self.documents_table.horizontalHeader().setStretchLastSection(False)
        self.documents_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self.documents_table)

        # Панель кнопок
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.setContentsMargins(0, 10, 0, 0)

        upload_btn = QPushButton("Загрузить документ")
        upload_btn.setFixedSize(160, 36)
        upload_btn.setStyleSheet(self._button_style("success"))
        upload_btn.clicked.connect(self._upload_document)
        btn_layout.addWidget(upload_btn)

        download_btn = QPushButton("Скачать выбранные")
        download_btn.setFixedSize(160, 36)
        download_btn.setStyleSheet(self._button_style("primary"))
        download_btn.clicked.connect(self._download_selected_documents)
        btn_layout.addWidget(download_btn)

        delete_btn = QPushButton("Удалить выбранные")
        delete_btn.setFixedSize(160, 36)
        delete_btn.setStyleSheet(self._button_style("danger"))
        delete_btn.clicked.connect(self._delete_selected_documents)
        btn_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setFixedSize(120, 36)
        refresh_btn.setStyleSheet(self._button_style("outline"))
        refresh_btn.clicked.connect(self._load_documents_list)
        btn_layout.addWidget(refresh_btn)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        info_label = QLabel("Совет: Используйте чекбоксы для выбора нескольких документов")
        info_label.setStyleSheet("font-size: 11px; color: #6C7A8A; margin-top: 5px;")
        layout.addWidget(info_label)

        self._load_documents_list()
        return tab

    def _load_classes_to_combo(self, combo: QComboBox) -> None:
        """Загрузка классов в выпадающий список"""
        try:
            classes = api_client.get_classes_list()
            combo.clear()
            for cls in classes:
                combo.addItem(cls.get("name", f"Класс {cls['id']}"), cls.get("id"))
        except Exception as e:
            print(f"Load classes error: {e}")

    def _load_attendance_report(self) -> None:
        """Загрузка отчета посещаемости"""
        try:
            class_id = self.att_class_combo.currentData()
            if class_id == "all":
                class_id = None
            period = self.att_period_combo.currentIndex()

            report = api_client.get_attendance_report(class_id, period)
            self.attendance_table.setRowCount(len(report))

            for i, cls in enumerate(report):
                self.attendance_table.setItem(i, 0, QTableWidgetItem(cls.get("class_name", "-")))
                self.attendance_table.setItem(i, 1, QTableWidgetItem(str(cls.get("present", 0))))
                self.attendance_table.setItem(i, 2, QTableWidgetItem(str(cls.get("absent", 0))))
                self.attendance_table.setItem(i, 3, QTableWidgetItem(str(cls.get("total", 0))))

                percent = cls.get("attendance_percent", 0)
                percent_item = QTableWidgetItem(f"{percent:.1f}%")
                if percent >= 90:
                    percent_item.setForeground(QColor("#28A745"))
                elif percent >= 70:
                    percent_item.setForeground(QColor("#FFA500"))
                else:
                    percent_item.setForeground(QColor("#DC3545"))
                self.attendance_table.setItem(i, 4, percent_item)
                self.attendance_table.setItem(i, 5, QTableWidgetItem(str(cls.get("total_visits", 0))))

        except Exception as e:
            print(f"Load attendance report error: {e}")

    def _export_attendance_report(self) -> None:
        """Экспорт отчета посещаемости в CSV"""
        try:
            date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"attendance_report_{date_str}.csv"
            file_path, _ = QFileDialog.getSaveFileName(self, "Сохранить отчет", filename, "CSV files (*.csv)")

            if file_path:
                with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(["ОТЧЕТ ПО ПОСЕЩАЕМОСТИ"])
                    writer.writerow(["Дата формирования:", datetime.now().strftime("%d.%m.%Y %H:%M:%S")])
                    writer.writerow(["Класс:", self.att_class_combo.currentText()])
                    writer.writerow(["Период:", self.att_period_combo.currentText()])
                    writer.writerow([])
                    writer.writerow(["Класс", "Присутствовали", "Отсутствовали", "Всего", "% посещаемости", "Посещений"])

                    for row in range(self.attendance_table.rowCount()):
                        writer.writerow([
                            self.attendance_table.item(row, 0).text(),
                            self.attendance_table.item(row, 1).text(),
                            self.attendance_table.item(row, 2).text(),
                            self.attendance_table.item(row, 3).text(),
                            self.attendance_table.item(row, 4).text(),
                            self.attendance_table.item(row, 5).text()
                        ])

                QMessageBox.information(self, "Успех", f"Отчет сохранен в:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось экспортировать отчет: {str(e)}")

    def _load_documents_list(self) -> None:
        """Загрузка списка документов с чекбоксами"""
        try:
            documents = api_client.get_documents()
            self.documents_table.setRowCount(len(documents))
            self.selected_documents = {}

            for i, doc in enumerate(documents):
                checkbox = QCheckBox()
                checkbox.stateChanged.connect(lambda state, row=i: self._on_checkbox_changed(row, state))
                self.documents_table.setCellWidget(i, 0, checkbox)

                doc_id = doc.get("id", "")
                id_item = QTableWidgetItem(str(doc_id))
                id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.documents_table.setItem(i, 1, id_item)

                filename = doc.get("original_filename", "")
                self.documents_table.setItem(i, 2, QTableWidgetItem(filename))

                file_type = doc.get("file_type", "")
                type_item = QTableWidgetItem(file_type)
                type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.documents_table.setItem(i, 3, type_item)

                date_str = doc.get("created_at", "")
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    pass
                date_item = QTableWidgetItem(date_str)
                date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.documents_table.setItem(i, 4, date_item)

                self.selected_documents[i] = {"id": doc_id, "selected": False, "filename": filename}

            self.documents_table.setAlternatingRowColors(True)

        except Exception as e:
            print(f"Load documents error: {e}")

    def _on_checkbox_changed(self, row: int, state: int) -> None:
        """Обработчик изменения состояния чекбокса"""
        if row in self.selected_documents:
            self.selected_documents[row]["selected"] = (state == Qt.CheckState.Checked.value)

    def _get_selected_document_ids(self) -> list:
        """Получение списка ID выбранных документов"""
        return [data["id"] for row, data in self.selected_documents.items() if data.get("selected", False)]

    def _download_selected_documents(self) -> None:
        """Скачивание выбранных документов"""
        selected_ids = self._get_selected_document_ids()
        if not selected_ids:
            QMessageBox.warning(self, "Ошибка", "Выберите хотя бы один документ")
            return

        folder_path = QFileDialog.getExistingDirectory(self, "Выберите папку для сохранения")
        if not folder_path:
            return

        success = 0
        for doc_id in selected_ids:
            try:
                if api_client.download_document(doc_id):
                    success += 1
            except:
                pass
        QMessageBox.information(self, "Результат", f"Скачано: {success} из {len(selected_ids)}")

    def _delete_selected_documents(self) -> None:
        """Удаление выбранных документов"""
        selected_ids = self._get_selected_document_ids()
        if not selected_ids:
            QMessageBox.warning(self, "Ошибка", "Выберите хотя бы один документ")
            return

        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Удалить {len(selected_ids)} документ(ов)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = 0
            for doc_id in selected_ids:
                if api_client.delete_document(doc_id):
                    success += 1
            QMessageBox.information(self, "Результат", f"Удалено: {success} из {len(selected_ids)}")
            self._load_documents_list()

    def _upload_document(self) -> None:
        """Загрузка нового документа"""
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите файл", "", "Все файлы (*.*)")
        if not file_path:
            return

        description, ok = QInputDialog.getText(self, "Описание", "Введите описание документа:")
        if not ok:
            return

        try:
            result = api_client.upload_document(file_path, description)
            if result:
                QMessageBox.information(self, "Успех", f"Файл загружен: {result.get('filename')}")
                self._load_documents_list()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

    def _table_style(self) -> str:
        """Стиль для таблицы"""
        return """
            QTableWidget {
                background-color: white;
                border: 1px solid #E5E9F0;
                border-radius: 8px;
                gridline-color: #E5E9F0;
                font-family: 'Anonymous Pro';
                font-size: 11px;
                alternate-background-color: #F8F9FA;
            }
            QTableWidget::item { padding: 4px; }
            QHeaderView::section {
                background-color: #F8F9FA;
                font-weight: 600;
                padding: 4px;
                border: none;
                border-bottom: 1px solid #E5E9F0;
                font-size: 11px;
            }
            QTableWidget::indicator { width: 14px; height: 14px; }
        """

    def _tab_style(self) -> str:
        """Стиль для вкладок"""
        return """
            QTabWidget::pane {
                border: 1px solid #E5E9F0;
                border-radius: 8px;
                background-color: white;
                margin-top: -1px;
            }
            QTabBar::tab {
                font-family: 'Anonymous Pro';
                font-size: 12px;
                padding: 4px 12px;
                background-color: #F5F7FA;
                border-radius: 6px;
                margin-right: 3px;
            }
            QTabBar::tab:selected {
                background-color: #114F99;
                color: white;
            }
            QTabBar::tab:hover:!selected {
                background-color: #E8F0FE;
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
                    border-radius: 5px;
                    font-family: 'Anonymous Pro';
                    font-size: 11px;
                    font-weight: bold;
                    padding: 3px 8px;
                }
                QPushButton:hover { background-color: #218838; }
            """,
            "primary": """
                QPushButton {
                    background-color: #114F99;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    font-family: 'Anonymous Pro';
                    font-size: 11px;
                    font-weight: bold;
                    padding: 3px 8px;
                }
                QPushButton:hover { background-color: #0B3D73; }
            """,
            "danger": """
                QPushButton {
                    background-color: #DC3545;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    font-family: 'Anonymous Pro';
                    font-size: 11px;
                    font-weight: bold;
                    padding: 3px 8px;
                }
                QPushButton:hover { background-color: #C82333; }
            """,
            "outline": """
                QPushButton {
                    background-color: transparent;
                    color: #114F99;
                    border: 1px solid #114F99;
                    border-radius: 5px;
                    font-family: 'Anonymous Pro';
                    font-size: 11px;
                    padding: 3px 8px;
                }
                QPushButton:hover { background-color: rgba(17, 79, 153, 0.1); }
            """
        }
        return styles.get(level, styles["primary"])