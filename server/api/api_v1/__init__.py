from fastapi import APIRouter
from .auth import router as auth_router
from .classes import router as classes_router
from .documents import router as documents_router
from .grades import router as grades_router
from .qrcode import router as qrcode_router
from .reports import router as reports_router
from .keysys import router as keysys_router
from .library import router as library_router
from .meal import router as meal_router
from .schedule import router as schedule_router
from .students import router as students_router
from .teachers import router as teachers_router
from .users import router as users_router
from .notifications import router as notifications_router
from .parents import router as parents_router

router = APIRouter(prefix="/api/v1")
router.include_router(auth_router)
router.include_router(qrcode_router)
router.include_router(keysys_router)
router.include_router(library_router)
router.include_router(schedule_router)
router.include_router(notifications_router)
router.include_router(classes_router)
router.include_router(documents_router)
router.include_router(grades_router)
router.include_router(reports_router)
router.include_router(meal_router)
router.include_router(students_router)
router.include_router(teachers_router)
router.include_router(users_router)
router.include_router(parents_router)
