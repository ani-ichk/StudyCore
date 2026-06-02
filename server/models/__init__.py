"""Модели для бд StudyCore."""
from .base import Base
from .user import User
from .role import Role, UserRole
from .student import Student
from .parent import Parent
from .group import Class
from .subject import Subject
from .homework import Homework
from .attendance import AttendanceLog
from .notification import Notification
from .meal import MealAccount, MealTransaction
from .menu import Menu
from .book import Book, LibraryLoan
from .grade import Grade
from .room import Room
from .key import Key, KeyLog, KeyAllowedRole, KeyAction
from .schedule import Schedule
from .qr_code import QRCode
from .enums import NotificationType, EventType, RoomType, TransactionType
from .teacher import Teacher
from .document import Document

__all__ = [
    "Base",
    "User",
    "Role",
    "UserRole",
    "Student",
    "Parent",
    "Class",
    "Subject",
    "Homework",
    "AttendanceLog",
    "Notification",
    "MealAccount",
    "MealTransaction",
    "Book",
    "LibraryLoan",
    "Grade",
    "Room",
    "Key",
    "KeyLog",
    "KeyAllowedRole",
    "KeyAction",
    "Schedule",
    "QRCode",
    "NotificationType",
    "EventType",
    "RoomType",
    "TransactionType",
    "Menu",
    "Teacher",
    "Document"
]