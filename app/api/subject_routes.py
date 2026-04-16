from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.db import SessionLocal
from app.models.subject import Subject
from app.models.department import Department
from app.schemas.subject_schema import SubjectCreate, SubjectResponse
from app.core.security import require_role, get_current_user

router = APIRouter(prefix="/subjects", tags=["Subjects"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Create Subject (HOD Only)
@router.post("/", response_model=SubjectResponse)
def create_subject(
    request: SubjectCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role("HOD"))
):
    department = db.query(Department).filter(Department.id == request.department_id).first()
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")

    subject = Subject(
        name=request.name,
        code=request.code,
        semester=request.semester,
        department_id=request.department_id
    )

    db.add(subject)
    db.commit()
    db.refresh(subject)

    return subject


# List Subjects (Authenticated Users)
@router.get("/", response_model=List[SubjectResponse])
def list_subjects(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return db.query(Subject).all()