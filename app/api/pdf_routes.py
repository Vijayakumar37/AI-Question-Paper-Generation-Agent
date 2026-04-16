import os
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from app.database.db import SessionLocal
from app.models.pdf import PDF
from app.models.subject import Subject
from app.core.security import require_role
from app.rag.loader import load_pdf
from app.rag.chunker import split_documents
from app.rag.vector_store import store_documents

router = APIRouter(prefix="/pdf", tags=["PDF Upload"])

UPLOAD_DIR = "uploads"

if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/upload")
def upload_pdf(
    subject_id: int = Form(...),
    unit: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(require_role("Professor"))
):
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as f:
        f.write(file.file.read())

    # Store PDF info in database
    pdf_record = PDF(
        subject_id=subject_id,
        unit=unit,
        file_path=file_path
    )

    db.add(pdf_record)
    db.commit()
    db.refresh(pdf_record)

    # ===== RAG PROCESSING =====
    documents = load_pdf(file_path)
    chunks = split_documents(documents)
    store_documents(chunks)

    return {"message": "PDF uploaded and processed successfully"}