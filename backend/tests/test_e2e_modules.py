from fastapi.testclient import TestClient
from app.main import app
from app.utils.seed_data import seed_database
from app.database import SessionLocal
from app.models.course import Course

# Ensure database is seeded for tests
seed_database()

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "AI Sign Language" in data["message"]
    assert len(data["active_services"]) >= 14


# 1. User Authentication & Role-Based Access
def test_user_authentication_and_roles():
    test_email = "test_user_e2e@mira.ai"
    reg_res = client.post("/auth/register", json={
        "full_name": "Test E2E User",
        "email": test_email,
        "password": "Password123!",
        "role": "Learner"
    })
    # Allowed to succeed or return 400 if already exists
    assert reg_res.status_code in [200, 400]

    login_res = client.post("/auth/login", json={
        "email": "learner@mira.ai",
        "password": "Password123!"
    })
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data
    assert token_data["role"] == "Learner"

    signai_login = client.post("/auth/login", json={
        "email": "instructor@signai.com",
        "password": "instructor123"
    })
    assert signai_login.status_code == 200
    assert signai_login.json()["role"] == "Instructor"


# 2. Learner Profile Management
def test_learner_profile():
    profile_res = client.get("/profiles/1")
    assert profile_res.status_code == 200
    profile_data = profile_res.json()
    assert profile_data is not None
    assert profile_data["learning_level"] == "Intermediate"
    assert "ASL" in profile_data["learning_goal"]


# 3. Sign Language Course Management
def test_courses_catalog():
    # Verify course presence or seed sample course if empty
    db = SessionLocal()
    try:
        count = db.query(Course).count()
        if count == 0:
            sample_course = Course(
                title="Beginner ASL Alphabet & Numbers",
                category="Beginner Sign Language",
                description="Learn basic American Sign Language alphabet.",
                level="Beginner"
            )
            db.add(sample_course)
            db.commit()
    finally:
        db.close()

    courses_res = client.get("/courses/")
    assert courses_res.status_code == 200
    courses = courses_res.json()
    assert isinstance(courses, list)
    assert len(courses) >= 1

    # Verify case-insensitive / alias role check for Instructor and Administrator
    inst_login = client.post("/auth/login", json={
        "email": "instructor@mira.ai",
        "password": "Password123!"
    })
    inst_token = inst_login.json()["access_token"]
    create_res = client.post(
        "/courses/",
        json={
            "title": "Test Role-Checked Course",
            "category": "Beginner Sign Language",
            "description": "Course created by Instructor role.",
            "level": "Beginner",
        },
        headers={"Authorization": f"Bearer {inst_token}"},
    )
    assert create_res.status_code == 200


# 4. Gesture Recognition Engine (Multi-Model & Ensemble)
def test_gesture_recognition_multi_model():
    dummy_landmarks = [[0.5, 0.5, 0.0] for _ in range(21)]
    for m in ["cnn", "lstm", "transformer", "sklearn", "ensemble"]:
        res = client.post("/gesture/predict-landmarks", json={
            "landmarks": dummy_landmarks,
            "model_type": m
        })
        assert res.status_code == 200
        data = res.json()
        assert "recognized_sign" in data or "selected_model" in data or "gesture" in data


# 5. Pose & Hand Tracking Engine
def test_model_status():
    status_res = client.get("/prediction/models")
    assert status_res.status_code == 200
    models = status_res.json()
    assert "cnn" in models
    assert "lstm" in models
    assert "transformer" in models
    assert "sklearn" in models


# 6. Sign Accuracy Assessment Engine
def test_assessment_evaluation():
    dummy_landmarks = [[0.5, 0.5, 0.0] for _ in range(21)]
    res = client.post("/assessment/evaluate", json={
        "user_id": 1,
        "gesture_name": "HELLO",
        "expected_sign": "HELLO",
        "recognized_sign": "HELLO",
        "landmarks": dummy_landmarks,
        "hand_shape_score": 92.0,
        "motion_score": 90.0,
        "timing_score": 95.0,
        "position_score": 93.0
    })
    assert res.status_code == 200
    data = res.json()
    assert data["overall_accuracy"] > 0
    assert "scores" in data


# 7. AI Feedback & Correction Engine
def test_feedback_generation():
    res = client.post("/feedback/generate", params={
        "hand_shape": 65.0,
        "motion": 85.0,
        "timing": 70.0,
        "position": 90.0
    })
    assert res.status_code == 200
    data = res.json()
    assert "feedback" in data


# 8. Learning Progress Intelligence Engine
def test_learning_intelligence_analytics():
    res = client.post("/analytics/progress", params={
        "accuracy": 88.5,
        "practice_count": 15
    })
    assert res.status_code == 200
    data = res.json()
    assert "skill_level" in data or "improvement_rate" in data or "weak_area" in data


# 9. Assessment & Certification Module
def test_certification():
    eval_res = client.post("/certificate/evaluate", params={"user_id": 1, "score": 92})
    assert eval_res.status_code == 200
    data = eval_res.json()
    assert "certificate_level" in data

    issue_res = client.post("/certificate/issue", params={"user_name": "Sarah Miller", "score": 95})
    assert issue_res.status_code == 200


# 10. Performance Scoring Engine (Weighted Formula)
def test_performance_scoring():
    res = client.post("/scoring/calculate", json={
        "user_id": 1,
        "gesture_accuracy": 90.0,
        "assessment_score": 85.0,
        "lesson_completion": 95.0,
        "practice_consistency": 80.0,
        "improvement_rate": 88.0
    })
    assert res.status_code == 200
    data = res.json()
    assert "overall_score" in data
    assert "mastery_level" in data


# 11. Dashboards (Learner, Instructor, Trainer, Admin)
def test_dashboards():
    inst_res = client.get("/dashboard/instructor")
    assert inst_res.status_code == 200
    trainer_res = client.get("/dashboard/trainer")
    assert trainer_res.status_code == 200
    admin_res = client.get("/dashboard/admin")
    assert admin_res.status_code == 200


# 12. Notification & Reminder System
def test_notifications():
    res = client.get("/notifications/1")
    assert res.status_code == 200


# 13. Reports & Export System
def test_reports_exports():
    pdf_res = client.get("/reports/learning/pdf?download=false")
    assert pdf_res.status_code == 200
    excel_res = client.get("/reports/assessment/excel?download=false")
    assert excel_res.status_code == 200


# 14. Video Management & Datasets Catalog
def test_video_and_datasets():
    vid_res = client.get("/video/catalog")
    assert vid_res.status_code == 200
    assert vid_res.json()["count"] >= 1

    ds_res = client.get("/datasets/")
    assert ds_res.status_code == 200
    assert ds_res.json()["count"] == 4
    
    asl_res = client.get("/datasets/asl_alphabet/samples")
    assert asl_res.status_code == 200
    assert "sample_accuracy_benchmark" in asl_res.json()
