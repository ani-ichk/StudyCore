from pydantic import BaseModel
from typing import List, Optional

class TeacherInfoResponse(BaseModel):
    user_id: int
    qualification: Optional[str] = None
    experience: Optional[int] = None
    subjects: List[str] = []

    class Config:
        from_attributes = True