from fastapi import APIRouter
from .views.grades_views import router as grades_router

router = APIRouter()
router.include_router(grades_router)