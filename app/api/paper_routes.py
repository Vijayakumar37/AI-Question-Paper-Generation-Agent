from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.services.paper_service import generate_question_paper_service
from fastapi.responses import FileResponse
from app.utils.pdf_export import export_question_paper_pdf
from app.utils.docx_export import export_question_paper_docx 


router = APIRouter(
    prefix="/question-paper",
    tags=["Question Paper"]
)


@router.post("/generate")
def generate_question_paper(
    subject_id: int,
    section_id: int,
    exam_type: str,
    count_2_marks: int = 10,
    count_16_marks: int = 5,
    db: Session = Depends(get_db)
):
    result, error = generate_question_paper_service(
        db, subject_id, section_id, exam_type, count_2_marks, count_16_marks
    )

    if error:
        raise HTTPException(status_code=404, detail=error)

    return result

@router.post("/export-pdf")
def export_pdf(
    subject_id: int,
    section_id: int,
    exam_type: str,
    count_2_marks: int = 10,
    count_16_marks: int = 5,
    db: Session = Depends(get_db)
):
    data, error = generate_question_paper_service(
        db, subject_id, section_id, exam_type, count_2_marks, count_16_marks
    )

    if error:
        raise HTTPException(status_code=404, detail=error)

    filepath = export_question_paper_pdf(data)

    return FileResponse(
        path=filepath,
        filename="question_paper.pdf",
        media_type="application/pdf"
    )

@router.post("/export-docx")
def export_docx(
    subject_id: int,
    section_id: int,
    exam_type: str,
    count_2_marks: int = 10,
    count_16_marks: int = 5,
    db: Session = Depends(get_db)
):
    data, error = generate_question_paper_service(
        db, subject_id, section_id, exam_type, count_2_marks, count_16_marks
    )

    if error:
        raise HTTPException(status_code=404, detail=error)

    filepath = export_question_paper_docx(data)

    return FileResponse(
        path=filepath,
        filename="question_paper.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )