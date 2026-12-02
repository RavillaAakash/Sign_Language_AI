from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_evaluate_assessment_api():
    payload = {
        "user_id": 1,
        "gesture_name": "HELLO",
        "expected_sign": "HELLO",
        "hand_shape_score": 90.0,
        "motion_score": 85.0,
        "timing_score": 88.0,
        "position_score": 92.0
    }
    response = client.post("/assessment/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["expected_sign"] == "HELLO"
    assert data["overall_accuracy"] > 80.0
    assert data["result"] == "Pass"


def test_assessment_summary_api():
    response = client.get("/assessment/summary/1")
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert "avg_accuracy" in data
