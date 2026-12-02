import os
from datetime import datetime, timezone
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas

# Dedicated certificates directory
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CERTIFICATES_DIR = os.path.join(BACKEND_DIR, "certificates")
os.makedirs(CERTIFICATES_DIR, exist_ok=True)


def _draw_certificate_decorations_and_watermark(canv: canvas.Canvas, doc):
    """Draws ornamental borders, corner badges, and a neat watermark on the certificate canvas."""
    width, height = doc.pagesize

    canv.saveState()

    # --- 1. Neat Watermark ---
    # Draw faint diagonal watermark text
    canv.saveState()
    canv.translate(width / 2, height / 2)
    canv.rotate(32)
    
    # Try using alpha if supported in ReportLab Color
    watermark_color = colors.Color(0.58, 0.44, 0.86, alpha=0.08)
    canv.setFillColor(watermark_color)
    canv.setFont("Helvetica-BoldOblique", 38)
    canv.drawCentredString(0, 30, "SIGN LANGUAGE AI  •  VERIFIED")
    canv.setFont("Helvetica-Oblique", 18)
    canv.drawCentredString(0, -5, "OFFICIAL DIGITAL CREDENTIAL  •  AUTHENTICATED")
    canv.restoreState()

    # Central watermark rosette/seal outline
    canv.saveState()
    seal_color = colors.Color(0.65, 0.55, 0.85, alpha=0.06)
    canv.setStrokeColor(seal_color)
    canv.setFillColor(seal_color)
    canv.setLineWidth(1.5)
    canv.circle(width / 2, height / 2 - 10, 110, stroke=1, fill=0)
    canv.circle(width / 2, height / 2 - 10, 100, stroke=1, fill=0)
    canv.restoreState()

    # --- 2. Neat Borders ---
    # Outer dark/purple border
    outer_border_color = colors.HexColor("#4C1D95") # Deep Purple
    canv.setStrokeColor(outer_border_color)
    canv.setLineWidth(3)
    canv.rect(20, 20, width - 40, height - 40)

    # Inset fine accent border
    inner_border_color = colors.HexColor("#8B5CF6") # Vivid Purple
    canv.setStrokeColor(inner_border_color)
    canv.setLineWidth(1)
    canv.rect(26, 26, width - 52, height - 52)

    # Secondary inner hairline border
    slate_border_color = colors.HexColor("#CBD5E1") # Slate Accent
    canv.setStrokeColor(slate_border_color)
    canv.setLineWidth(0.5)
    canv.rect(30, 30, width - 60, height - 60)

    # --- 3. Corner Accents ---
    corner_size = 24
    canv.setStrokeColor(outer_border_color)
    canv.setLineWidth(2)

    # Top-left corner
    canv.line(22, height - 22, 22 + corner_size, height - 22)
    canv.line(22, height - 22, 22, height - 22 - corner_size)

    # Top-right corner
    canv.line(width - 22, height - 22, width - 22 - corner_size, height - 22)
    canv.line(width - 22, height - 22, width - 22, height - 22 - corner_size)

    # Bottom-left corner
    canv.line(22, 22, 22 + corner_size, 22)
    canv.line(22, 22, 22, 22 + corner_size)

    # Bottom-right corner
    canv.line(width - 22, 22, width - 22 - corner_size, 22)
    canv.line(width - 22, 22, width - 22, 22 + corner_size)

    canv.restoreState()


def generate_certificate_pdf(
    filename: str,
    learner_name: str,
    score: int or float,
    level: str,
    cert_id: str,
    course_name: str = "Sign Language Learning & Assessment Program",
    issue_date: str = None
) -> str:
    """
    Generates an official certificate PDF in the separate certificates folder
    with a neat watermark and elegant italic text typography.
    """
    if not issue_date:
        issue_date = datetime.now(timezone.utc).strftime("%B %d, %Y")

    # Always ensure file is placed in the dedicated certificates directory
    base_name = os.path.basename(filename)
    if not base_name.endswith(".pdf"):
        base_name += ".pdf"
    filepath = os.path.join(CERTIFICATES_DIR, base_name)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=landscape(letter),
        leftMargin=45,
        rightMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    # Custom typography styles prioritizing elegant italic text
    inst_style = ParagraphStyle(
        "CertInstitution",
        parent=styles["Normal"],
        fontName="Helvetica-BoldOblique",
        fontSize=12,
        leading=15,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#7C3AED"),
        spaceAfter=4
    )

    title_style = ParagraphStyle(
        "CertTitle",
        parent=styles["Title"],
        fontName="Helvetica-BoldOblique",
        fontSize=26,
        leading=30,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1E1B4B"),
        spaceAfter=10
    )

    preamble_style = ParagraphStyle(
        "CertPreamble",
        parent=styles["Normal"],
        fontName="Times-Italic",
        fontSize=13,
        leading=16,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#475569"),
        spaceAfter=8
    )

    name_style = ParagraphStyle(
        "CertLearnerName",
        parent=styles["Normal"],
        fontName="Times-BoldItalic",
        fontSize=28,
        leading=32,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#5B21B6"),
        spaceAfter=10
    )

    body_style = ParagraphStyle(
        "CertBody",
        parent=styles["BodyText"],
        fontName="Times-Italic",
        fontSize=12,
        leading=18,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#334155"),
        spaceAfter=8
    )

    course_style = ParagraphStyle(
        "CertCourse",
        parent=styles["Normal"],
        fontName="Helvetica-BoldOblique",
        fontSize=16,
        leading=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#6D28D9"),
        spaceAfter=8
    )

    details_style = ParagraphStyle(
        "CertDetails",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=11,
        leading=15,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=18
    )

    footer_label_style = ParagraphStyle(
        "CertFooterLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8,
        leading=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#94A3B8")
    )

    footer_value_style = ParagraphStyle(
        "CertFooterValue",
        parent=styles["Normal"],
        fontName="Times-BoldItalic",
        fontSize=11,
        leading=13,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1E293B")
    )

    elements = []

    # Spacing and Header
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("<i>SIGN LANGUAGE AI ACADEMY</i>", inst_style))
    elements.append(Paragraph("<i>CERTIFICATE OF ACHIEVEMENT</i>", title_style))
    elements.append(Spacer(1, 6))

    # Preamble and Learner Name (All with italic text)
    elements.append(Paragraph("<i>This is to certify that</i>", preamble_style))
    elements.append(Paragraph(f"<i>{learner_name}</i>", name_style))

    # Completion Body with italic text
    elements.append(
        Paragraph(
            "<i>has successfully demonstrated practical fluency, gesture accuracy, and assessment excellence in</i>",
            body_style
        )
    )
    elements.append(
        Paragraph(
            f"<i>{course_name} — {level} Tier</i>",
            course_style
        )
    )
    elements.append(
        Paragraph(
            f"<i>Achieved an evaluated performance score of <b>{score}%</b> with verified proficiency credentials.</i>",
            details_style
        )
    )

    elements.append(Spacer(1, 14))

    # Footer section with verification details and authorized signature in italic typography
    footer_data = [
        [
            Paragraph(f"<i>{issue_date}</i>", footer_value_style),
            Paragraph(f"<i>{cert_id}</i>", footer_value_style),
            Paragraph("<i>Mira Director</i>", footer_value_style)
        ],
        [
            Paragraph("<i>Date of Issuance</i>", footer_label_style),
            Paragraph("<i>Verification Certificate ID</i>", footer_label_style),
            Paragraph("<i>Authorized Signature & Seal</i>", footer_label_style)
        ]
    ]

    col_widths = [180, 240, 180]
    footer_table = Table(footer_data, colWidths=col_widths)
    footer_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LINEBELOW', (0, 0), (0, 0), 1, colors.HexColor("#CBD5E1")),
        ('LINEBELOW', (1, 0), (1, 0), 1, colors.HexColor("#CBD5E1")),
        ('LINEBELOW', (2, 0), (2, 0), 1, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))

    elements.append(footer_table)

    # Build PDF with watermark and decorative frame canvas callback
    doc.build(elements, onFirstPage=_draw_certificate_decorations_and_watermark)

    return filepath


def generate_pdf(
    filename,
    title,
    content
):
    """
    Standard generic PDF generator (e.g. for reports).
    Saves in reports/certificates appropriately.
    """
    # If the filename or title indicates a certificate, delegate to generate_certificate_pdf
    if "certificate" in filename.lower() or "certificate" in title.lower():
        return generate_certificate_pdf(
            filename=filename,
            learner_name="Valued Sign Language Learner",
            score=95,
            level="Professional",
            cert_id=f"CERT-SLAI-{os.path.splitext(os.path.basename(filename))[0]}",
            course_name=title
        )

    # Generic report PDF
    doc = SimpleDocTemplate(
        filename
    )

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            title,
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            content,
            styles["BodyText"]
        )
    )

    doc.build(elements)

    return filename