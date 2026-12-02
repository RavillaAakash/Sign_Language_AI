import cv2
from app.ai_models.hand_tracker import detect_hands
from app.ai_models.pose_tracker import detect_pose
from app.ai_models.gesture_classifier import predict_gesture


def process_image(path):
    image = cv2.imread(path)
    if image is None:
        return {
            "status": "error",
            "message": "Could not read image file",
            "recognized_sign": "UNKNOWN",
            "confidence": 0.0,
            "hands_detected": 0,
            "hand_landmarks": [],
            "pose_landmarks": []
        }

    try:
        hands = detect_hands(image)
    except Exception:
        hands = []

    try:
        pose = detect_pose(image)
    except Exception:
        pose = []

    prediction = predict_gesture(hands)

    return {
        "status": "success",
        "recognized_sign": prediction.get("gesture", "UNKNOWN"),
        "confidence": prediction.get("confidence", 0.0),
        "hands_detected": len(hands),
        "hand_landmarks": hands,
        "pose_landmarks": pose,
        "prediction": prediction
    }


def process_landmarks(landmarks):
    """
    Processes landmark array directly sent from MediaPipe frontend.
    """
    if not landmarks:
        return {
            "status": "warning",
            "message": "No landmarks provided",
            "recognized_sign": "UNKNOWN",
            "confidence": 0.0,
            "prediction": {"gesture": "UNKNOWN", "confidence": 0.0}
        }

    prediction = predict_gesture(landmarks)

    return {
        "status": "success",
        "recognized_sign": prediction.get("gesture", "UNKNOWN"),
        "confidence": prediction.get("confidence", 0.0),
        "hands_detected": 1 if len(landmarks) > 0 else 0,
        "prediction": prediction
    }