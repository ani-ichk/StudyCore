"""Страницы для всех ролей"""

from .admin_pages import AdminMainWindow
from .teacher_pages import TeacherMainWindow
from .student_pages import StudentMainWindow
from .parent_pages import ParentMainWindow
from .deputy_pages import DeputyMainWindow
from .security_pages import SecurityMainWindow
from .cashier_pages import CashierMainWindow
from .librarian_pages import LibrarianMainWindow
from .director_pages import DirectorMainWindow

__all__ = [
    'AdminMainWindow',
    'TeacherMainWindow',
    'StudentMainWindow',
    'ParentMainWindow',
    'DeputyMainWindow',
    'SecurityMainWindow',
    'CashierMainWindow',
    'LibrarianMainWindow',
    'DirectorMainWindow',
]