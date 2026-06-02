from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"
    PARENT = "parent"
    STAFF = "staff"
    DEPUTY = "deputy"
    SECURITY = "security"
    CASHIER = "cashier"
    LIBRARIAN = "librarian"
    DIRECTOR = "director"


class QRCodePurpose(str, Enum):
    ATTENDANCE = "attendance"
    LIBRARY = "library"
    MEAL = "meal"
    ENTRANCE = "entrance"


class EventType(str, Enum):
    IN = "IN"
    OUT = "OUT"