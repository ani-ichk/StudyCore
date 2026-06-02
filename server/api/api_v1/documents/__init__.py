import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
from pathlib import Path
from datetime import datetime

from server.core import get_db
from server.schemas import DocumentResponse, DocumentUploadResponse
from server.models import Document, User
from server.api.api_v1.auth.dependencies import require_roles

router = APIRouter()

DOCUMENTS_DIR = Path("data/documents")
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/", response_model=List[DocumentResponse])
async def get_all_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"]))
):
    documents = db.query(Document).order_by(Document.created_at.desc()).all()
    return documents


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"]))
):
    try:
        original_filename = file.filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{timestamp}_{original_filename}"
        file_path = DOCUMENTS_DIR / safe_filename

        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        file_ext = os.path.splitext(original_filename)[1].lower()
        file_type_map = {
            ".pdf": "PDF", ".doc": "Word", ".docx": "Word", ".xls": "Excel",
            ".xlsx": "Excel", ".ppt": "PowerPoint", ".pptx": "PowerPoint",
            ".txt": "Text", ".jpg": "Image", ".jpeg": "Image", ".png": "Image"
        }
        file_type = file_type_map.get(file_ext, "Unknown")

        document = Document(
            filename=safe_filename,
            original_filename=original_filename,
            file_type=file_type,
            file_size=len(content),
            file_path=str(file_path),
            description=description,
            uploaded_by=current_user.id
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return DocumentUploadResponse(
            id=document.id,
            filename=original_filename,
            message="Файл успешно загружен"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка загрузки: {str(e)}")


@router.get("/download/{document_id}")
async def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"]))
):
    from fastapi.responses import FileResponse

    document = db.query(Document).get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")

    file_path = Path(document.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Файл не найден")

    return FileResponse(
        path=str(file_path),
        filename=document.original_filename,
        media_type="application/octet-stream"
    )


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"]))
):
    document = db.query(Document).get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")

    file_path = Path(document.file_path)
    if file_path.exists():
        file_path.unlink()

    db.delete(document)
    db.commit()

    return {"message": "Документ удален"}