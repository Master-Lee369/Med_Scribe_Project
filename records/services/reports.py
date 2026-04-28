from io import BytesIO
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def generate_docx(record):
    buffer = BytesIO()
    doc = Document()
    doc.add_heading("Clinical Documentation Report", level=1)
    doc.add_paragraph(f"Patient: {record.patient_name}")
    doc.add_paragraph(f"Doctor: {record.doctor.username if record.doctor else 'N/A'}")
    doc.add_paragraph(f"Status: {record.status}")
    doc.add_paragraph(f"Confidence Score: {record.confidence_score}")

    doc.add_heading("Cleaned Transcript", level=2)
    doc.add_paragraph(record.cleaned_transcript or "")

    doc.add_heading("Structured Note", level=2)
    for key, value in (record.structured_note or {}).items():
        doc.add_paragraph(f"{key}: {value}")

    doc.save(buffer)
    buffer.seek(0)
    return buffer


def generate_pdf(response, record):
    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4
    y = height - 50

    def write_line(text, step=18):
        nonlocal y
        p.drawString(40, y, text[:110])
        y -= step
        if y < 60:
            p.showPage()
            y = height - 50

    write_line("Clinical Documentation Report", 24)
    write_line(f"Patient: {record.patient_name}")
    write_line(f"Doctor: {record.doctor.username if record.doctor else 'N/A'}")
    write_line(f"Status: {record.status}")
    write_line(f"Confidence Score: {record.confidence_score}")
    write_line(" ")
    write_line("Cleaned Transcript:", 20)
    for line in (record.cleaned_transcript or "").splitlines():
        write_line(line)

    write_line(" ")
    write_line("Structured Note:", 20)
    for key, value in (record.structured_note or {}).items():
        write_line(f"{key}: {value}")

    p.save()