from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import Document, Project
from app.services.parser import DocumentParser
from app.core.config import settings
import os
import shutil
import uuid

router = APIRouter(prefix="/upload", tags=["upload"])

@router.post("/")
async def upload_document(
    project_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Validate project
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Validate file size and type
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")
    
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".pdf", ".docx"]:
        raise HTTPException(status_code=400, detail="Unsupported file format (PDF, Word only)")

    # Save file
    file_id = str(uuid.uuid4())
    save_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{ext}")
    with open(save_path, "wb") as f:
        f.write(content)

    # Parse content
    try:
        text = DocumentParser.extract_text(save_path)
        if not text:
            raise Exception("Failed to extract text from document")
    except Exception as e:
        if os.path.exists(save_path):
            os.remove(save_path)
        raise HTTPException(status_code=500, detail=f"Parsing error: {str(e)}")

    # Save to DB
    doc = Document(
        project_id=project_id,
        filename=file.filename,
        content_text=text,
        word_count=len(text.split())
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return {
        "id": doc.id,
        "filename": doc.filename,
        "preview": DocumentParser.get_preview(text, 200),
        "word_count": doc.word_count
    }

@router.get("/{id}")
def get_document(id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return {
        "id": doc.id,
        "filename": doc.filename,
        "preview": DocumentParser.get_preview(doc.content_text, 200),
        "word_count": doc.word_count
    }
