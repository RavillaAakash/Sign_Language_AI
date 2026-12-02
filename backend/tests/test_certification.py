import os
from app.services.certification_service import evaluate_certificate, generate_certificate_record
from app.exports.pdf_generator import CERTIFICATES_DIR


def test_evaluate_certificate():
    assert evaluate_certificate(92) == "Professional"
    assert evaluate_certificate(78) == "Advanced"
    assert evaluate_certificate(65) == "Intermediate"
    assert evaluate_certificate(30) == "Beginner"


def test_generate_certificate_record():
    record = generate_certificate_record("Test User", 88, course_name="ASL Beginner")
    assert record["user_name"] == "Test User"
    assert record["score"] == 88
    assert record["level"] == "Advanced"
    assert record["certificate_id"].startswith("CERT-SLAI-")
    assert record["filename"].startswith("Test User_")
    assert record["filename"].endswith("ASL Beginner_Advanced.pdf")
    assert record["pdf_path"].endswith(record["filename"])
    # Verify certificate is stored in dedicated certificates folder
    assert os.path.dirname(os.path.abspath(record["pdf_path"])) == os.path.abspath(CERTIFICATES_DIR)
    assert os.path.exists(record["pdf_path"])
    assert os.path.getsize(record["pdf_path"]) > 0
    os.remove(record["pdf_path"])
