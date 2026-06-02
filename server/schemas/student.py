from typing import Optional
from pydantic import BaseModel


class StudentInfoResponse(BaseModel):
    user_id: int
    class_name: Optional[str] = None
    class_id: Optional[int] = None
    birth_date: Optional[str] = None
    enrollment_date: Optional[str] = None

    class Config:
        from_attributes = True