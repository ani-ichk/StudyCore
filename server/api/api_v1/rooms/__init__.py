from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from server.core import get_db
from server.api.api_v1.auth.dependencies import get_current_user
from server.models import Room
from pydantic import BaseModel


class RoomResponse(BaseModel):
    id: int
    number: str
    description: str

    class Config:
        from_attributes = True


router = APIRouter()


@router.get("/", response_model=List[RoomResponse])
async def get_all_rooms(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Получить список всех кабинетов"""
    rooms = db.query(Room).order_by(Room.number).all()
    return rooms