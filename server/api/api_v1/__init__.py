from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .grades import router as grades_router
from .meal import router as meal_router
from .notifications import router as notifications_router
from .qrcode import router as qrcode_router
from .keysys import router as keysys_router
from .library import router as library_router
from .schedule.schedule_sys import router as schedule_router
from .classes import router as classes_router
from .reports import router as reports_router
from .documents import router as documents_router
from .students import router as students_router
from .teachers import router as teachers_router
from .parents import router as parents_router
from .subjects import router as subjects_router
from .rooms import router as rooms_router
from .attendance import router as attendance_router

router = APIRouter()

# Подключаем все роутеры с правильными префиксами
router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(users_router, prefix="/users", tags=["users"])
router.include_router(grades_router, prefix="/grades", tags=["grades"])
router.include_router(meal_router, prefix="/meal", tags=["meal"])
router.include_router(notifications_router, tags=["notifications"])
router.include_router(qrcode_router, prefix="/qrcode", tags=["qrcode"])
router.include_router(keysys_router, prefix="/keys", tags=["keys"])
router.include_router(library_router, prefix="/library", tags=["library"])
router.include_router(schedule_router, prefix="/schedule", tags=["schedule"])
router.include_router(classes_router, prefix="/classes", tags=["classes"])
router.include_router(reports_router, prefix="/reports", tags=["reports"])
router.include_router(documents_router, prefix="/documents", tags=["documents"])
router.include_router(students_router, prefix="/students", tags=["students"])
router.include_router(teachers_router, prefix="/teachers", tags=["teachers"])
router.include_router(parents_router, prefix="/parents", tags=["parents"])
router.include_router(subjects_router, prefix="/subjects", tags=["subjects"])
router.include_router(rooms_router, prefix="/rooms", tags=["rooms"])
router.include_router(attendance_router, prefix="/attendance", tags=["attendance"])