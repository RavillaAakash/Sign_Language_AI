from pydantic import BaseModel
from typing import Optional, List, Any


class AssessmentRequest(BaseModel):
    user_id: Optional[int] = 1
    gesture_name: str
    expected_sign: Optional[str] = None
    recognized_sign: Optional[str] = None
    landmarks: Optional[List[Any]] = None
    hand_shape_score: Optional[float] = None
    motion_score: Optional[float] = None
    timing_score: Optional[float] = None
    position_score: Optional[float] = None
    attempt: Optional[int] = 1