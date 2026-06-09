from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DocumentBase(BaseModel):
    filename: str
    original_filename: str
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    description: Optional[str] = None


class DocumentCreate(DocumentBase):
    uploaded_by: int
    file_path: str


class DocumentResponse(DocumentBase):
    id: int
    uploaded_by: int
    created_at: datetime
    file_path: str

    class Config:
        from_attributes = True


class DocumentUploadResponse(BaseModel):
    id: int
    filename: str
    message: str