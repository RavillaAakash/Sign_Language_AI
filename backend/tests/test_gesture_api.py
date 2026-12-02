from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_predict_landmarks_api():
    landmarks = [
        {"x": 0.5, "y": 0.5, "z": 0.0} for _ in range(21)
    ]
    response = client.post(
        "/gesture/predict-landmarks",
        json={"landmarks": landmarks, "gesture_context": "HELLO"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "recognized_sign" in data
    assert "confidence" in data
