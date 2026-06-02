from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from server.models.enums import NotificationType


class NotificationBase(BaseModel):
    user_id: int
    type: NotificationType
    message: str


class NotificationCreate(NotificationBase):
    user_id: int


class NotificationResponse(NotificationBase):
    id: int
    user_id: int
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationOut(NotificationCreate):
    id: int
    is_read: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

    class Config:
        from_attributes = True



class NotificationUpdate(BaseModel):
    is_read: bool = True


class NotificationListOut(BaseModel):
    id: int
    user_id: int
    type: NotificationType
    message: str
    is_read: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

    class Config:
        from_attributes = True
