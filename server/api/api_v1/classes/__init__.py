from fastapi import APIRouter
from .views.classes_views import router as classes_router

router = APIRouter()
router.include_router(classes_router)