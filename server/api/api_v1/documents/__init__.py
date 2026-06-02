from fastapi import APIRouter
from .views.documents_views import router as documents_router

router = APIRouter()
router.include_router(documents_router)