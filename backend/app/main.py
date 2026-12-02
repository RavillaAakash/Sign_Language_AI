from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.database import Base, engine
from app.middleware.error_handler import global_exception_handler
from app.ai_models.model_manager import load_models
from app.utils.seed_data import seed_database

from app.routes import (
    auth,
    profile,
    courses,
    lessons,
    learning,
    practice,
    progress,
    gesture,
    assessment,
    feedback,
    analytics,
    recommendation,
    quiz,
    certification,
    scoring,
    dashboard,
    notification,
    reports,
    prediction,
    video,
    datasets
)

Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    try:
        load_models()
    except Exception as e:
        print(f"[init_models] Warning: {e}")
    try:
        seed_database()
    except Exception as e:
        print(f"[seed_database] Warning: {e}")
    yield


app = FastAPI(
    title="AI Sign Language Learning & Assessment Platform",
    description="Full-stack AI platform for Sign Language gesture recognition, real-time feedback, interactive courses, and performance assessment.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register All 14 Core Feature Routers & Microservices
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(courses.router)
app.include_router(lessons.router)
app.include_router(learning.router)
app.include_router(practice.router)
app.include_router(progress.router)
app.include_router(gesture.router)
app.include_router(assessment.router)
app.include_router(feedback.router)
app.include_router(analytics.router)
app.include_router(recommendation.router)
app.include_router(quiz.router)
app.include_router(certification.router)
app.include_router(scoring.router)
app.include_router(dashboard.router)
app.include_router(notification.router)
app.include_router(reports.router)
app.include_router(prediction.router)
app.include_router(video.router)
app.include_router(datasets.router)

app.add_exception_handler(Exception, global_exception_handler)
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.get("/")
def home():
    return {
        "message": "AI Sign Language Learning & Assessment Platform Backend Running",
        "version": "1.0.0",
        "documentation": "/docs",
        "active_services": [
            "User Authentication & RBAC",
            "Learner Profile Management",
            "Course & Content Management",
            "Gesture Recognition Engine (CNN, LSTM, Transformer, Scikit-Learn)",
            "Pose & Hand Tracking Engine (MediaPipe)",
            "Sign Accuracy Assessment Engine",
            "AI Feedback & Correction Engine",
            "Learning Progress Intelligence Engine",
            "Assessment & Certification Module",
            "Performance Scoring Engine (Weighted Formula)",
            "Dashboards & Analytics (Learner, Instructor, Trainer, Admin)",
            "Notification & Reminder System",
            "Reports & Export System (PDF, Excel)",
            "Video Management Service",
            "Sign Language Datasets Catalog (ASL Alphabet, SL MNIST, WLASL, RWTH-PHOENIX)",
            "Real-time WebSocket Streaming (/gesture/ws)"
        ]
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "sign_language_ai_backend",
        "version": "1.0.0"
    }

