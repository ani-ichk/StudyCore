from .enums import (
    EventType, 
    QRCodePurpose, 
    UserRole
)
from .user import (
    UserBase, 
    UserCreate, 
    UserUpdate,
    UserLogin, 
    UserResponse
)
from .auth import (
    PasswordChangeRequest,
    PasswordResetRequest,
    RefreshTokenRequest,
    TokenResponse,
)
from .qrcode import (
    AttendanceEventResponse,
    AttendanceHistoryItem,
    QRCodeGenerateRequest,
    QRCodeResponse,
    QRCodeScanRequest,
)
from .library import (
    BookCreate, 
    BookOut, 
    LoanCreate, 
    LoanOut, 
    ReturnBook,
)
from .key_system import (
    KeyActionCreate,
    KeyActionOut,
    KeyBase,
    KeyCreate,
    KeyHistoryOut,
    KeyListOut,
    KeyOut,
    KeyUpdate,
    KeyActionBase,
    KeyLogBase,
    KeyLogCreate,
    KeyLogOut,
)
from .schedule import (
    ScheduleBase,
    ScheduleCreate,
    ScheduleResponse,
    ScheduleUpdate,
)
from .notification import (
    NotificationCreate,
    NotificationListOut,
    NotificationOut,
    NotificationUpdate,
)

from .meal import (
    MealBalanceResponse,
    MealTopupRequest,
    MealWithdrawRequest,
    MealTransactionResponse,
)

from .menu import (
    MenuBase,
    MenuCreate,
    MenuUpdate,
    MenuResponse,
    TodayMenuResponse,
)

from .document import (
    DocumentBase,
    DocumentCreate,
    DocumentResponse,
    DocumentUploadResponse,
)

from .grade import (
    GradeBase,
    GradeCreate,
    GradeResponse,
)

from .homework import (
    HomeworkBase,
    HomeworkCreate,
    HomeworkResponse,
)

from .classes import (
    ClassCreate,
    ClassUpdate,
    ClassResponse,
    StudentInClassResponse,
    AddStudentToClassRequest,
)

from .reports import (
    ClassReport,
    TeacherReport,
    StudentReport,
)

from .parent import (
    ChildResponse,
)

from .student import (
    StudentInfoResponse,
)

from .teacher import (
    TeacherInfoResponse,
)

__all__ = [
    "EventType",
    "QRCodePurpose",
    "UserRole",
    "UserBase",
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "PasswordChangeRequest",
    "PasswordResetRequest",
    "RefreshTokenRequest",
    "TokenResponse",
    "AttendanceEventResponse",
    "AttendanceHistoryItem",
    "QRCodeGenerateRequest",
    "QRCodeResponse",
    "QRCodeScanRequest",
    "BookCreate", 
    "BookOut", 
    "LoanCreate", 
    "LoanOut", 
    "ReturnBook",
    "KeyActionCreate",
    "KeyActionOut",
    "KeyBase",
    "KeyCreate",
    "KeyHistoryOut",
    "KeyListOut",
    "KeyOut",
    "KeyUpdate",
    "KeyActionBase",
    "KeyLogBase",
    "KeyLogCreate",
    "KeyLogOut",
    "ScheduleBase",
    "ScheduleCreate",
    "ScheduleResponse",
    "ScheduleUpdate",
    "NotificationCreate",
    "NotificationListOut",
    "NotificationOut",
    "NotificationUpdate",
    "MealBalanceResponse",
    "MealTopupRequest",
    "MealWithdrawRequest",
    "MealTransactionResponse",
    "MenuBase",
    "MenuCreate",
    "MenuUpdate",
    "MenuResponse",
    "TodayMenuResponse",
    "DocumentBase",
    "DocumentCreate",
    "DocumentResponse",
    "DocumentUploadResponse",
    "GradeBase",
    "GradeCreate",
    "GradeResponse",
    "HomeworkBase",
    "HomeworkCreate",
    "HomeworkResponse",
    "ClassCreate",
    "ClassUpdate",
    "ClassResponse",
    "StudentInClassResponse",
    "AddStudentToClassRequest",
    "ClassReport",
    "TeacherReport",
    "StudentReport",
    "ChildResponse",
    "StudentInfoResponse",
    "TeacherInfoResponse",
    "UserUpdate"
]