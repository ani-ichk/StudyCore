"""Пользовательский интерфейс приложения Study Core"""

from .base_window import BaseMainWindow
from .modules.attendance_widget import AttendanceWidget
from .modules.meal_widget import MealWidget
from .modules.reports_widget import ReportsWidget
from .modules.settings_widget import SettingsWidget
from .modules.notifications_widget import NotificationsWidget
from .modules.qrpopup import QRPopup, QRScannerConfig

__all__ = [
    'BaseMainWindow',
    'AttendanceWidget',
    'MealWidget',
    'ReportsWidget',
    'SettingsWidget',
    'NotificationsWidget',
    'QRPopup',
    'QRScannerConfig'
]