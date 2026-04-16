from sqlalchemy.orm import Session
from app.models.question import Question
from app.models.subject import Subject
from app.models.section import Section
from app.models.department import Department
from app.models.question_paper import QuestionPaper


def generate_question_paper_service(
    db: Session,
    subject_id: int,
    section_id: int,
    exam_type: str,
    count_2_marks: int = None,
    count_16_marks: int = None
):
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        return None, "Subject not found"

    section = db.query(Section).filter(Section.id == section_id).first()
    if not section:
        return None, "Section not found"

    department = db.query(Department).filter(
        Department.id == subject.department_id
    ).first()

    units = db.query(Question.unit).filter(
        Question.subject_id == subject_id
    ).distinct().all()

    section_a = []
    section_b = []

    for unit in units:
        two_marks_records = db.query(Question).filter(
            Question.subject_id == subject_id,
            Question.unit == unit[0],
            Question.marks == 2
        ).all()

        sixteen_marks_records = db.query(Question).filter(
            Question.subject_id == subject_id,
            Question.unit == unit[0],
            Question.marks == 16
        ).all()

        for record in two_marks_records:
            questions = record.question_text.split("\n")
            for q in questions:
                clean_q = q.strip()
                # Remove leading numbers and punctuations from old generations
                import re
                clean_q = re.sub(r"^[\d\.\-\)\s]+", "", clean_q)
                if clean_q:
                    section_a.append(clean_q)

        for record in sixteen_marks_records:
            questions = record.question_text.split("\n")
            for q in questions:
                clean_q = q.strip()
                # Remove leading numbers and punctuations
                import re
                clean_q = re.sub(r"^[\d\.\-\)\s]+", "", clean_q)
                if clean_q:
                    section_b.append(clean_q)
                    
    import random
    random.shuffle(section_a)
    random.shuffle(section_b)
    
    if count_2_marks:
        section_a = section_a[:count_2_marks]
    if count_16_marks:
        section_b = section_b[:count_16_marks]
        
    # Re-number them neatly
    section_a = [f"{i+1}. {q}" for i, q in enumerate(section_a)]
    section_b = [f"{i+1}. {q}" for i, q in enumerate(section_b)]
 
    paper = QuestionPaper(
        subject_id=subject_id,
        section_id=section_id,
        exam_type=exam_type
    )

    db.add(paper)
    db.commit()

    return {
        "department": department.name if department else None,
        "subject": subject.name,
        "class_section": section.name,
        "exam_type": exam_type,
        "section_a": section_a,
        "section_b": section_b
    }, None