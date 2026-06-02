from pydantic import BaseModel
from typing import Optional


class MenuBase(BaseModel):
    day_of_week: int
    breakfast: Optional[str] = None
    lunch: Optional[str] = None
    snack: Optional[str] = None


class MenuCreate(MenuBase):
    pass


class MenuUpdate(BaseModel):
    breakfast: Optional[str] = None
    lunch: Optional[str] = None
    snack: Optional[str] = None
    is_active: Optional[int] = None


class MenuResponse(MenuBase):
    id: int
    is_active: int

    class Config:
        from_attributes = True


class TodayMenuResponse(BaseModel):
    breakfast: str
    lunch: str
    snack: str