from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.db import SessionLocal
from app.models.department import Department
from app.schemas.department_schema import DepartmentCreate, DepartmentResponse
from app.core.security import require_role, get_current_user
from typing import List

router = APIRouter(prefix="/departments", tags=["Departments"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Create Department (HOD Only)
@router.post("/", response_model=DepartmentResponse)
def create_department(
    request: DepartmentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role("HOD"))
):
    existing = db.query(Department).filter(Department.name == request.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Department already exists")

    dept = Department(name=request.name)
    db.add(dept)
    db.commit()
    db.refresh(dept)

    return dept


# List Departments (Authenticated Users)
@router.get("/", response_model=List[DepartmentResponse])
def list_departments(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return db.query(Department).all()