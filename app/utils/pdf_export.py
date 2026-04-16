from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import ListFlowable, ListItem
from reportlab.lib.units import inch
import os
from datetime import datetime


def export_question_paper_pdf(data: dict):

    filename = f"question_paper_{datetime.now().timestamp()}.pdf"
    filepath = os.path.join("exports", filename)

    os.makedirs("exports", exist_ok=True)

    doc = SimpleDocTemplate(filepath, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    normal = styles["Normal"]
    heading = styles["Heading1"]

    # Title
    elements.append(Paragraph(data["department"], heading))
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph(f"Subject: {data['subject']}", normal))
    elements.append(Paragraph(f"Class: {data['class_section']}", normal))
    elements.append(Paragraph(f"Exam: {data['exam_type']}", normal))
    elements.append(Spacer(1, 0.3 * inch))

    # Section A
    elements.append(Paragraph("SECTION A (2 Marks)", heading))
    elements.append(Spacer(1, 0.2 * inch))

    for q in data["section_a"]:
        elements.append(Paragraph(q, normal))
        elements.append(Spacer(1, 0.1 * inch))

    elements.append(Spacer(1, 0.3 * inch))

    # Section B
    elements.append(Paragraph("SECTION B (16 Marks)", heading))
    elements.append(Spacer(1, 0.2 * inch))

    for q in data["section_b"]:
        elements.append(Paragraph(q, normal))
        elements.append(Spacer(1, 0.1 * inch))

    doc.build(elements)

    return filepath