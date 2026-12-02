from fastapi import APIRouter
from fastapi.responses import FileResponse
import os

from app.exports.pdf_generator import generate_pdf
from app.exports.excel_generator import generate_excel

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


@router.get("/learning/pdf")
def learning_report_pdf(download: bool = False):
    filepath = generate_pdf(
        "learning_report.pdf",
        "Learning Progress & Analytics Report",
        "Sign Language AI Platform - Learner Progress, Accuracy Metrics, and Performance Evaluation."
    )
    if download and os.path.exists(filepath):
        return FileResponse(
            path=filepath,
            filename="learning_report.pdf",
            media_type="application/pdf"
        )
    return {
        "status": "success",
        "file": filepath,
        "download_url": "/reports/learning/pdf?download=true"
    }


@router.get("/assessment/excel")
def assessment_report_excel(download: bool = False):
    data = [
        ["Learner Name", "Role", "Accuracy Score", "Mastery Level", "Status"],
        ["Alex Morgan", "Learner", "92.5%", "Professional", "Certified"],
        ["Jordan Lee", "Learner", "84.0%", "Advanced", "In Progress"],
        ["Taylor Swift", "Learner", "68.5%", "Intermediate", "In Progress"],
    ]
    filepath = generate_excel("assessment_report.xlsx", data)
    if download and os.path.exists(filepath):
        return FileResponse(
            path=filepath,
            filename="assessment_report.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    return {
        "status": "success",
        "file": filepath,
        "download_url": "/reports/assessment/excel?download=true"
    }