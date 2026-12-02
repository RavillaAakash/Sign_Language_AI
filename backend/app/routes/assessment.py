from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.assessment import Assessment
from app.schemas.assessment_schema import AssessmentRequest
from app.services.assessment_service import evaluate_gesture_assessment

router = APIRouter(
    prefix="/assessment",
    tags=["Assessment"]
)


@router.post("/evaluate")
def evaluate_sign(
    data: AssessmentRequest,
    db: Session = Depends(get_db)
):
    target_gesture = data.gesture_name or data.expected_sign or "HELLO"

    res = evaluate_gesture_assessment(
        expected_sign=target_gesture,
        recognized_sign=data.recognized_sign,
        landmarks=data.landmarks,
        hand_shape=data.hand_shape_score,
        motion=data.motion_score,
        timing=data.timing_score,
        position=data.position_score
    )

    assessment_record = Assessment(
        user_id=data.user_id or 1,
        gesture_name=target_gesture,
        hand_shape_accuracy=res["scores"]["hand_shape"],
        motion_accuracy=res["scores"]["motion"],
        timing_accuracy=res["scores"]["timing"],
        position_accuracy=res["scores"]["position"],
        overall_accuracy=res["overall_accuracy"]
    )

    try:
        db.add(assessment_record)
        db.commit()
        db.refresh(assessment_record)
        rec_id = assessment_record.id
    except Exception:
        db.rollback()
        rec_id = None

    return {
        "assessment_id": rec_id,
        "gesture": target_gesture,
        "expected_sign": res["expected_sign"],
        "recognized_sign": res["recognized_sign"],
        "match": res["match"],
        "overall_accuracy": res["overall_accuracy"],
        "passed": res["passed"],
        "result": res["result"],
        "scores": res["scores"],
        "mistakes": res["mistakes"],
        "feedback": res["feedback"],
        "status": "completed"
    }


@router.get("/history/{user_id}")
def get_user_assessment_history(
    user_id: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    items = (
        db.query(Assessment)
        .filter(Assessment.user_id == user_id)
        .order_by(Assessment.created_at.desc())
        .limit(limit)
        .all()
    )

    history = []
    for item in items:
        passed = item.overall_accuracy >= 70.0
        history.append({
            "id": item.id,
            "gesture": item.gesture_name,
            "accuracy": item.overall_accuracy,
            "result": "Pass" if passed else "Fail",
            "created_at": item.created_at.isoformat() if item.created_at else None,
            "scores": {
                "hand_shape": item.hand_shape_accuracy,
                "motion": item.motion_accuracy,
                "timing": item.timing_accuracy,
                "position": item.position_accuracy,
            }
        })

    return {"user_id": user_id, "history": history}


@router.get("/summary/{user_id}")
def get_user_assessment_summary(
    user_id: int,
    db: Session = Depends(get_db)
):
    items = db.query(Assessment).filter(Assessment.user_id == user_id).all()
    if not items:
        return {
            "user_id": user_id,
            "attempted": 0,
            "passed": 0,
            "failed": 0,
            "avg_accuracy": 0.0,
            "best_score": 0.0,
            "current_streak": 0
        }

    attempted = len(items)
    passed = sum(1 for i in items if i.overall_accuracy >= 70.0)
    failed = attempted - passed
    avg_accuracy = round(sum(i.overall_accuracy for i in items) / attempted, 2)
    best_score = round(max(i.overall_accuracy for i in items), 2)

    # Simple streak calculation
    streak = 0
    for item in reversed(items):
        if item.overall_accuracy >= 70.0:
            streak += 1
        else:
            break

    return {
        "user_id": user_id,
        "attempted": attempted,
        "passed": passed,
        "failed": failed,
        "avg_accuracy": avg_accuracy,
        "best_score": best_score,
        "current_streak": streak
    }