from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
from typing import List, Any, Optional
import shutil
import os

from app.services.prediction_service import predict_static_sign, predict_multi_model
from app.ai_models.model_manager import get_all_models_status

router = APIRouter(
    prefix="/prediction",
    tags=["AI Prediction"]
)


class MultiModelRequest(BaseModel):
    landmarks: Optional[List[Any]] = None
    image_base64: Optional[str] = None
    model_type: Optional[str] = "ensemble"


@router.get("/models")
def get_ai_models():
    """Returns active AI model engines (CNN, LSTM, Transformer, Scikit-Learn) and status."""
    return get_all_models_status()


@router.post("/gesture-multi")
def predict_gesture_multi(payload: MultiModelRequest):
    """Predicts gesture using specified AI model (CNN, LSTM, Transformer, Scikit-Learn, or Ensemble)."""
    res = predict_multi_model(
        landmarks=payload.landmarks,
        image_path=None,
        model_type=payload.model_type
    )
    return res


@router.post("/sign")
async def predict_sign(
    file: UploadFile = File(...)
):
    os.makedirs("uploads", exist_ok=True)
    safe_name = os.path.basename(file.filename or "sign_upload.bin")
    path = os.path.join("uploads", safe_name)

    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = predict_static_sign(path)
    return result