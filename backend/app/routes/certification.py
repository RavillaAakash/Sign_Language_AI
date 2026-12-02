import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.services.certification_service import (
    evaluate_certificate,
    generate_certificate_record
)
from app.exports.pdf_generator import CERTIFICATES_DIR

router = APIRouter(
    prefix="/certificate",
    tags=["Certification"]
)


@router.post("/evaluate")
def certification(user_id: int, score: int):
    level = evaluate_certificate(score)
    return {
        "user_id": user_id,
        "certificate_level": level,
        "status": "Eligible"
    }


@router.post("/issue")
def issue_certificate(
    user_name: str, 
    score: int = 95, 
    course_name: str = "Sign Language Learning & Assessment Program",
    level: str = None
):
    record = generate_certificate_record(user_name, score, course_name=course_name, level=level)
    return {
        "status": "success",
        "certificate": record
    }


@router.get("/download/{cert_identifier:path}")
def download_certificate(cert_identifier: str):
    """Streams the generated PDF certificate with watermark and italic text from the certificates folder."""
    safe_identifier = os.path.basename(cert_identifier)
    cert_dir_real = os.path.realpath(CERTIFICATES_DIR)

    # Ensure .pdf extension
    req_name = safe_identifier if safe_identifier.endswith(".pdf") else f"{safe_identifier}.pdf"
    filepath = os.path.realpath(os.path.join(cert_dir_real, req_name))
    if not filepath.startswith(cert_dir_real + os.sep):
        raise HTTPException(status_code=400, detail="Invalid certificate identifier")

    if not os.path.exists(filepath):
        # Also check without extension or prefix
        alt_filepath = os.path.realpath(os.path.join(cert_dir_real, safe_identifier))
        if alt_filepath.startswith(cert_dir_real + os.sep) and os.path.exists(alt_filepath):
            filepath = alt_filepath
        else:
            # Look for any matching file in CERTIFICATES_DIR containing the identifier
            matched = None
            if os.path.exists(cert_dir_real):
                for f in os.listdir(cert_dir_real):
                    if safe_identifier in f or f.startswith(safe_identifier):
                        matched = os.path.join(cert_dir_real, f)
                        break
            if matched:
                filepath = matched
            else:
                raise HTTPException(status_code=404, detail="Certificate PDF not found in certificates directory")

    return FileResponse(
        path=filepath,
        filename=os.path.basename(filepath),
        media_type="application/pdf"
    )


@router.get("/list")
def list_certificates():
    """Lists all certificates generated in the dedicated certificates folder."""
    if not os.path.exists(CERTIFICATES_DIR):
        return {"certificates": []}
    files = [f for f in os.listdir(CERTIFICATES_DIR) if f.endswith(".pdf")]
    return {
        "certificates_directory": CERTIFICATES_DIR,
        "count": len(files),
        "files": files
    }