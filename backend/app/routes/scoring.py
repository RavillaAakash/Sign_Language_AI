from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.score import PerformanceScore
from app.services.scoring_service import (
    calculate_learning_score,
    calculate_mastery,
    generate_user_evaluation
)

router = APIRouter(
    prefix="/scoring",
    tags=["Performance Scoring"]
)


class ScoreRequest(BaseModel):
    user_id: int = 1
    gesture_accuracy: float
    assessment_score: float
    lesson_completion: float
    practice_consistency: float
    improvement_rate: float


@router.post("/calculate")
def calculate_score(
    payload: ScoreRequest,
    db: Session = Depends(get_db)
):
    overall = calculate_learning_score(
        payload.gesture_accuracy,
        payload.assessment_score,
        payload.lesson_completion,
        payload.practice_consistency,
        payload.improvement_rate
    )

    mastery = calculate_mastery(overall)

    result = PerformanceScore(
        user_id=payload.user_id,
        gesture_accuracy=payload.gesture_accuracy,
        assessment_score=payload.assessment_score,
        lesson_completion=payload.lesson_completion,
        practice_consistency=payload.practice_consistency,
        improvement_rate=payload.improvement_rate,
        overall_score=overall,
        mastery_level=mastery
    )

    try:
        db.add(result)
        db.commit()
        db.refresh(result)
        rec_id = result.id
    except Exception:
        db.rollback()
        rec_id = None

    return {
        "id": rec_id,
        "user_id": payload.user_id,
        "overall_score": overall,
        "mastery_level": mastery,
        "status": "success"
    }


@router.get("/evaluation/{user_id}")
def get_user_evaluation_endpoint(
    user_id: int,
    db: Session = Depends(get_db)
):
    evaluation = generate_user_evaluation(user_id, db)
    return evaluation