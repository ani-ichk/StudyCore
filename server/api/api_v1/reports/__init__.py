from fastapi import APIRouter
from .views.reports_view import router as reports_router

router = APIRouter()
router.include_router(reports_router)