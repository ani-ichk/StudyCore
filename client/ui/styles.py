"""Единые стили для всего приложения"""

MAIN_STYLE = """
QMainWindow {
    background-color: #F5F7FA;
}

QTableWidget {
    background-color: white;
    border: 1px solid #E5E9F0;
    border-radius: 10px;
    gridline-color: #E5E9F0;
    alternate-background-color: #F8F9FA;
}

QTableWidget::item {
    padding: 8px;
}

QHeaderView::section {
    background-color: #F8F9FA;
    font-weight: 600;
    padding: 8px;
    border: none;
    border-bottom: 1px solid #E5E9F0;
}

QGroupBox {
    font-family: 'Anonymous Pro';
    font-size: 15px;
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

QPushButton {
    border-radius: 6px;
    font-family: 'Anonymous Pro';
    font-size: 12px;
    padding: 6px 12px;
}

QPushButton[level="primary"] {
    background-color: #114F99;
    color: white;
    border: none;
    font-weight: bold;
}

QPushButton[level="primary"]:hover {
    background-color: #0B3D73;
}

QPushButton[level="success"] {
    background-color: #28A745;
    color: white;
    border: none;
    font-weight: bold;
}

QPushButton[level="success"]:hover {
    background-color: #218838;
}

QPushButton[level="danger"] {
    background-color: #DC3545;
    color: white;
    border: none;
    font-weight: bold;
}

QPushButton[level="danger"]:hover {
    background-color: #C82333;
}

QPushButton[level="outline"] {
    background-color: transparent;
    color: #114F99;
    border: 1px solid #114F99;
}

QPushButton[level="outline"]:hover {
    background-color: rgba(17, 79, 153, 0.1);
}

QLineEdit, QTextEdit, QComboBox {
    border: 1px solid #D1D1D6;
    border-radius: 8px;
    padding: 8px;
    font-size: 13px;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border-color: #114F99;
}

QTabWidget::pane {
    border: 1px solid #E5E9F0;
    border-radius: 10px;
    background-color: white;
}

QTabBar::tab {
    font-family: 'Anonymous Pro';
    font-size: 13px;
    padding: 8px 16px;
    background-color: #F5F7FA;
    border-radius: 6px;
    margin-right: 4px;
}

QTabBar::tab:selected {
    background-color: #114F99;
    color: white;
}

QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    border: none;
    background: #F0F2F5;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background: #C0C4C8;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #A0A4A8;
}

QProgressBar {
    border: 1px solid #E5E9F0;
    border-radius: 10px;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #28A745;
    border-radius: 10px;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #D1D1D6;
    background-color: white;
}

QCheckBox::indicator:checked {
    background-color: #114F99;
    border-color: #114F99;
}

QMessageBox {
    font-family: 'Anonymous Pro';
}
"""

LOGIN_STYLE = """
QDialog {
    background-color: #F5F7FA;
}

#leftPanel {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #114F99, stop:1 #0B2249);
    border: none;
}

#studyCoreBlock {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #EDF1F4, stop:0.35 #EDF1F4,
                                stop:0.51 #CAD3DC, stop:1 #CAD3DC);
    border-radius: 46px;
    border: 1px solid rgba(0, 0, 0, 0.1);
}

#studyCoreLabel {
    color: #0B2249;
    font-size: 42px;
    font-weight: bold;
    font-family: 'Anonymous Pro', 'Segoe UI', 'Arial', sans-serif;
    letter-spacing: 4px;
}

#rightPanel {
    background-color: #FFFFFF;
}

#formContainer {
    background-color: rgba(255, 255, 255, 0.05);
    border: 2px solid #5C5C5C;
    border-radius: 20px;
    padding: 40px;
    min-width: 380px;
    min-height: 450px;
}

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
}

QComboBox {
    border: 2px solid #5C5C5C;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 15px;
    background-color: #FFFFFF;
    min-height: 20px;
    color: #1A2C3E;
}

QComboBox:focus {
    border-color: #114F99;
}

QPushButton {
    background-color: #66001F;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 12px;
    font-size: 16px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #4A0016;
}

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
"""

SIDE_MENU_STYLE = """
QFrame {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #114F99, stop:1 #0B2249);
    border: none;
}

QPushButton {
    background: rgba(208, 208, 208, 0.21);
    border: 1px solid #8D8080;
    border-radius: 22px;
    font-family: 'Anonymous Pro';
    font-size: 16px;
    color: #FFFFFF;
    text-align: center;
    padding: 10px 8px;
}

QPushButton:hover {
    background: rgba(208, 208, 208, 0.35);
    border: 1px solid #FFFFFF;
}

QPushButton[active="true"] {
    background: rgba(208, 208, 208, 0.35);
    border: 1px solid #FFFFFF;
}
"""

TOP_MENU_STYLE = """
QFrame {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #EDF1F4, stop:1 #CAD3DC);
    border: none;
}

QLabel {
    font-family: 'Anonymous Pro';
}

#logoLabel {
    font-size: 24px;
    font-weight: bold;
    color: #0B2249;
    letter-spacing: 2px;
}

#welcomeLabel {
    font-size: 16px;
    color: #114F99;
    font-weight: 500;
}

#roleBadge {
    background: rgba(208, 208, 208, 0.29);
    border: 1px solid #3498DB;
    border-radius: 20px;
    font-family: 'Anonymous Pro';
    font-size: 12px;
    color: #3498DB;
}

#logoutButton {
    background: rgba(208, 208, 208, 0.29);
    border: 1px solid #66001F;
    border-radius: 20px;
    font-family: 'Anonymous Pro';
    font-size: 12px;
    color: #66001F;
}

#logoutButton:hover {
    background: rgba(208, 208, 208, 0.5);
}
"""