from fastapi import APIRouter
from .views.users_views import router as users_router

router = APIRouter()
router.include_router(users_router)