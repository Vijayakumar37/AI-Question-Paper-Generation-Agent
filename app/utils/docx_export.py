from docx import Document
import os
from datetime import datetime


def export_question_paper_docx(data: dict):

    filename = f"question_paper_{datetime.now().timestamp()}.docx"
    filepath = os.path.join("exports", filename)

    os.makedirs("exports", exist_ok=True)

    document = Document()

    document.add_heading(data["department"], level=1)
    document.add_paragraph(f"Subject: {data['subject']}")
    document.add_paragraph(f"Class: {data['class_section']}")
    document.add_paragraph(f"Exam: {data['exam_type']}")

    document.add_heading("SECTION A (2 Marks)", level=2)
    for q in data["section_a"]:
        document.add_paragraph(q)

    document.add_heading("SECTION B (16 Marks)", level=2)
    for q in data["section_b"]:
        document.add_paragraph(q)

    document.save(filepath)

    return filepath