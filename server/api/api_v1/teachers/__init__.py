from fastapi import APIRouter
from .views.teachers_view import router as teacher_router

router = APIRouter()
router.include_router(teacher_router)