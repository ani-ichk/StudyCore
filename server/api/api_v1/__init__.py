from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .grades import router as grades_router
from .meal import router as meal_router
from .notifications import router as notifications_router
from .qrcode import router as qrcode_router
from .keysys import router as keysys_router
from .library import router as library_router
from .schedule import router as schedule_router

router = APIRouter()

router.include_router(auth_router)
router.include_router(users_router, prefix="/users", tags=["users"])
router.include_router(grades_router, prefix="/grades", tags=["grades"])
router.include_router(meal_router, prefix="/meal", tags=["meal"])
router.include_router(notifications_router, prefix="/notifications", tags=["notifications"])
router.include_router(qrcode_router, prefix="/qrcode", tags=["qrcode"])
router.include_router(keysys_router, prefix="/keys", tags=["keys"])
router.include_router(library_router, prefix="/library", tags=["library"])
router.include_router(schedule_router, prefix="/schedule", tags=["schedule"])