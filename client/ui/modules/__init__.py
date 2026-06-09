"""Модули для переиспользования в разных ролях"""

from .attendance_widget import AttendanceWidget
from .meal_widget import MealWidget
from .notifications_widget import NotificationsWidget
from .admin_notifications_widget import AdminNotificationsWidget
from .reports_widget import ReportsWidget
from .settings_widget import SettingsWidget
from .qrpopup import QRPopup, QRScannerConfig

__all__ = [
    'AttendanceWidget',
    'MealWidget',
    'NotificationsWidget',
    'AdminNotificationsWidget',
    'ReportsWidget',
    'SettingsWidget',
    'QRPopup',
    'QRScannerConfig'
]