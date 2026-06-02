# Главный стиль приложения
MAIN_STYLE = """
/* Глобальные стили */
* {
    font-family: 'Segoe UI', 'Roboto', 'Arial', sans-serif;
}

QMainWindow {
    background-color: #f5f7fa;
}

/* ==================== БОКОВОЕ МЕНЮ (градиент) ==================== */
#sideMenu {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #114F99, stop:1 #0B2249);
    border: none;
}

/* Блок STUDY CORE на боковой панели */
#logoBlock {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #EDF1F4, stop:1 #CAD3DC);
    border-radius: 12px;
    margin: 20px 15px;
    padding: 12px;
}

#logoLabel {
    color: #0B2249;
    font-size: 18px;
    font-weight: bold;
    font-family: 'Segoe UI', 'Arial', sans-serif;
}

/* Кнопки бокового меню (эффект стекла) */
#menuButton {
    background-color: rgba(255, 255, 255, 0.08);
    color: #FFFFFF;
    text-align: left;
    padding: 12px 20px;
    font-size: 14px;
    font-weight: 500;
    border: none;
    border-radius: 10px;
    margin: 4px 12px;
    transition: all 0.3s ease;
}

#menuButton:hover {
    background-color: rgba(255, 255, 255, 0.2);
    padding-left: 25px;
}

#menuButton:pressed {
    background-color: rgba(255, 255, 255, 0.15);
}

/* Активная кнопка меню */
#menuButton[active="true"] {
    background-color: rgba(255, 255, 255, 0.25);
    border-left: 3px solid #FFFFFF;
}

/* Информация о пользователе на боковой панели */
#userInfoBlock {
    background-color: rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    margin: 15px;
    padding: 15px;
}

#userNameLabel {
    color: #FFFFFF;
    font-size: 14px;
    font-weight: bold;
}

#userRoleLabel {
    color: rgba(255, 255, 255, 0.7);
    font-size: 12px;
}

#logoutButton {
    background-color: rgba(220, 53, 69, 0.8);
    color: white;
    text-align: left;
    padding: 10px 20px;
    font-size: 14px;
    border: none;
    border-radius: 10px;
    margin: 15px;
}

#logoutButton:hover {
    background-color: rgba(220, 53, 69, 1);
}

/* ==================== ВЕРХНЯЯ ПАНЕЛЬ ==================== */
#topBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E5E9F0;
    padding: 12px 25px;
}

#pageTitle {
    color: #1A2C3E;
    font-size: 22px;
    font-weight: 600;
}

#userRoleBadge {
    background-color: #E8F0FE;
    color: #114F99;
    padding: 6px 15px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 500;
}

#dateTimeLabel {
    color: #6C7A8A;
    font-size: 13px;
}

/* ==================== ОСНОВНОЙ КОНТЕНТ ==================== */
#contentArea {
    background-color: #F5F7FA;
    padding: 20px;
}

/* Карточки (статистика) */
.statCard {
    background-color: #FFFFFF;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.statCard:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.statValue {
    font-size: 32px;
    font-weight: bold;
    color: #1A2C3E;
}

.statLabel {
    font-size: 14px;
    color: #6C7A8A;
    margin-top: 5px;
}

/* Таблицы */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E5E9F0;
    border-radius: 12px;
    gridline-color: #F0F2F5;
}

QTableWidget::item {
    padding: 10px;
}

QHeaderView::section {
    background-color: #F8F9FA;
    color: #4A5A6E;
    font-weight: 500;
    padding: 10px;
    border: none;
    border-bottom: 1px solid #E5E9F0;
}

/* Кнопки действий */
.actionButton {
    background-color: #114F99;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 500;
}

.actionButton:hover {
    background-color: #0B3D73;
}

.dangerButton {
    background-color: #66001F;
}

.dangerButton:hover {
    background-color: #4A0016;
}
"""

# Стиль для окна входа/регистрации
LOGIN_STYLE = """
#loginWindow {
    background-color: #F5F7FA;
}

/* Левая панель с градиентом */
#leftPanel {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #114F99, stop:1 #0B2249);
}

#studyCoreBlock {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #EDF1F4, stop:1 #CAD3DC);
    border-radius: 16px;
    padding: 15px 25px;
}

#studyCoreLabel {
    color: #0B2249;
    font-size: 24px;
    font-weight: bold;
    font-family: 'Segoe UI', 'Arial', sans-serif;
}

#welcomeLabel {
    color: rgba(255, 255, 255, 0.9);
    font-size: 28px;
    font-weight: 600;
}

#welcomeSubLabel {
    color: rgba(255, 255, 255, 0.7);
    font-size: 14px;
}

/* Правая панель формы */
#rightPanel {
    background-color: #FFFFFF;
}

#formContainer {
    background-color: rgba(255, 255, 255, 0.1);
    border: 2px solid rgba(0, 0, 0, 0.1);
    border-radius: 20px;
    padding: 30px;
}

/* Вкладки */
QTabWidget::pane {
    border: none;
    background: transparent;
}

QTabBar::tab {
    background: transparent;
    color: #5C5C5C;
    font-size: 16px;
    font-weight: 500;
    padding: 10px 20px;
    margin: 0 5px;
    border: none;
    border-bottom: 2px solid transparent;
}

QTabBar::tab:selected {
    color: #114F99;
    border-bottom: 2px solid #114F99;
}

QTabBar::tab:hover {
    color: #0B3D73;
}

/* Поля ввода с рамкой */
.loginInput {
    border: 2px solid #5C5C5C;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 14px;
    background-color: #FFFFFF;
}

.loginInput:focus {
    border-color: #114F99;
    outline: none;
}

/* Выбор роли */
#roleComboBox {
    border: 2px solid #5C5C5C;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 14px;
    background-color: #FFFFFF;
}

#roleComboBox:focus {
    border-color: #114F99;
}

/* Кнопка входа/регистрации */
#submitButton {
    background-color: #66001F;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 14px;
    font-size: 16px;
    font-weight: 600;
}

#submitButton:hover {
    background-color: #4A0016;
}

/* Чекбокс */
QCheckBox {
    color: #5C5C5C;
    font-size: 13px;
    spacing: 8px;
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