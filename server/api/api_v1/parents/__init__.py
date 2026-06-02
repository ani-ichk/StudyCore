from fastapi import APIRouter
from .views.parents_view import router as parents_router

router = APIRouter()
router.include_router(parents_router)