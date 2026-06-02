from fastapi import APIRouter
from .views.students_views import router as student_router

router = APIRouter()
router.include_router(student_router)