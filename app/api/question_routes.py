from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.db import SessionLocal
from app.models.question import Question
from app.models.subject import Subject
from app.rag.retriever import get_retriever
from app.services.llm_service import generate_questions
from app.core.security import require_role

router = APIRouter(prefix="/questions", tags=["Questions"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/generate")
def generate(
    subject_id: int,
    unit: int,
    marks: int,
    count: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role("Professor"))
):
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    retriever = get_retriever()
    docs = retriever.invoke(f"Unit {unit}")
    context = "\n".join([doc.page_content for doc in docs])

    generated_text = generate_questions(context, marks, count)

    # Store generated questions in DB (basic version)
    question_record = Question(
    subject_id=subject_id,
    unit=unit,
    marks=marks,
    question_text=generated_text,
    generated_by=current_user.id
)

    db.add(question_record)
    db.commit()

    return {"generated_questions": generated_text}
@router.get("/bank")
def view_question_bank(
    subject_id: int = None,
    unit: int = None,
    marks: int = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_role("Professor"))
):
    query = db.query(Question)

    if subject_id:
        query = query.filter(Question.subject_id == subject_id)
    if unit:
        query = query.filter(Question.unit == unit)
    if marks:
        query = query.filter(Question.marks == marks)

    return query.all()