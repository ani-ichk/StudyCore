from pydantic import BaseModel
from typing import List, Optional

class ChildResponse(BaseModel):
    user_id: int
    surname: str
    name: str
    patronymic: Optional[str] = None
    class_name: Optional[str] = None
    class_id: Optional[int] = None

    class Config:
        from_attributes = True