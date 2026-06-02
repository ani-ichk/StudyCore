from fastapi import APIRouter
from .views.schedule_view import router as schedule_router

router = APIRouter()
router.include_router(schedule_router)