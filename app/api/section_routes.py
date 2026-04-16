from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.db import SessionLocal
from app.models.section import Section
from app.models.department import Department
from app.schemas.section_schema import SectionCreate, SectionResponse
from app.core.security import require_role, get_current_user

router = APIRouter(prefix="/sections", tags=["Sections"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Create Section (HOD Only)
@router.post("/", response_model=SectionResponse)
def create_section(
    request: SectionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role("HOD"))
):
    department = db.query(Department).filter(Department.id == request.department_id).first()
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")

    section = Section(
        name=request.name,
        semester=request.semester,
        department_id=request.department_id
    )

    db.add(section)
    db.commit()
    db.refresh(section)

    return section


# List Sections (Authenticated Users)
@router.get("/", response_model=List[SectionResponse])
def list_sections(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return db.query(Section).all()