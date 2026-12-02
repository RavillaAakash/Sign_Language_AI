import uuid
import re
from datetime import datetime, timezone
from app.exports.pdf_generator import generate_certificate_pdf, CERTIFICATES_DIR


def evaluate_certificate(score):
    if score >= 90:
        level = "Professional"
    elif score >= 75:
        level = "Advanced"
    elif score >= 50:
        level = "Intermediate"
    else:
        level = "Beginner"
    return level


def generate_certificate_record(user_name, score, course_name="Sign Language Learning & Assessment Program", level=None):
    if not level:
        level = evaluate_certificate(score)
    cert_id = f"CERT-SLAI-{uuid.uuid4().hex[:8].upper()}"
    issue_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # Clean characters for valid filesystem naming
    clean_user = re.sub(r'[\\/*?:"<>|]', '', str(user_name)).strip()
    clean_course = re.sub(r'[\\/*?:"<>|]', '', str(course_name)).strip()
    clean_level = re.sub(r'[\\/*?:"<>|]', '', str(level)).strip()

    # File name starts with "<learner name_> and ends with "course name_level name"
    filename = f"{clean_user}_{clean_course}_{clean_level}.pdf"

    # Generates inside the dedicated certificates folder with neat watermark and italic text
    pdf_path = generate_certificate_pdf(
        filename=filename,
        learner_name=user_name,
        score=score,
        level=level,
        cert_id=cert_id,
        course_name=course_name,
        issue_date=issue_date
    )

    return {
        "certificate_id": cert_id,
        "user_name": user_name,
        "course_name": course_name,
        "filename": filename,
        "score": score,
        "level": level,
        "issue_date": issue_date,
        "pdf_path": pdf_path,
        "download_url": f"/certificate/download/{filename}"
    }