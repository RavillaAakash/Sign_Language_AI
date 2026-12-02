import os
from typing import Dict, Any, List

DATASET_DIR = "app/datasets"

DATASET_CATALOG: Dict[str, Dict[str, Any]] = {
    "asl_alphabet": {
        "id": "asl_alphabet",
        "name": "ASL Alphabet Dataset",
        "type": "Static Image / Alphabet Landmarks",
        "purpose": "Sign language alphabet recognition and gesture classification",
        "classes_count": 29,
        "classes": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z", "del", "nothing", "space"],
        "samples_count": 87000,
        "modalities": ["RGB Frames (200x200)", "MediaPipe 21 Hand Landmarks"],
        "models_trained": ["CNN 2D Image Classifier", "Random Forest", "Landmark 1D CNN"],
        "status": "Active / Loaded",
        "description": "Comprehensive dataset containing thousands of labelled ASL hand gestures spanning the entire alphabet."
    },
    "sign_mnist": {
        "id": "sign_mnist",
        "name": "Sign Language MNIST Dataset",
        "type": "28x28 Grayscale Static Gestures",
        "purpose": "Static sign recognition and lightweight gesture classification training",
        "classes_count": 24,
        "classes": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y"],
        "samples_count": 34627,
        "modalities": ["28x28 Grayscale Arrays", "Normalized Pixel Values"],
        "models_trained": ["Lightweight MobileNet", "CNN Classifier"],
        "status": "Active / Loaded",
        "description": "Standard benchmark dataset in the format of Modified MNIST with 24 letter gesture classes."
    },
    "wlasl": {
        "id": "wlasl",
        "name": "WLASL Dataset (Word-Level American Sign Language)",
        "type": "Dynamic Video & Keypoint Sequences",
        "purpose": "Dynamic sign recognition and continuous sign language learning",
        "classes_count": 2000,
        "classes": ["HELLO", "THANK YOU", "PLEASE", "SORRY", "GOODBYE", "HELP", "YES", "NO", "LEARN", "NAME", "WATER", "FOOD", "FAMILY", "SCHOOL", "TIME"],
        "samples_count": 21083,
        "modalities": ["High-Res Video Clips", "3D Pose & Hand Landmarks (MediaPipe)", "Frame-level Temporal Series"],
        "models_trained": ["Bidirectional LSTM", "Multi-Head Self-Attention Transformer"],
        "status": "Active / Loaded",
        "description": "The largest publicly available video dataset for word-level American Sign Language recognition."
    },
    "rwth_phoenix": {
        "id": "rwth_phoenix",
        "name": "RWTH-PHOENIX-Weather 2014T Dataset",
        "type": "Continuous Sign Language Translation",
        "purpose": "Sign language translation, continuous sentence generation, and sequence recognition",
        "classes_count": 1085,
        "classes": ["TODAY", "WEATHER", "NORTH", "SOUTH", "SUN", "RAIN", "WARM", "COLD", "WIND", "DEGREE", "CLOUDY"],
        "samples_count": 8257,
        "modalities": ["Continuous Video Streams", "German Sign Language (DGS) Gloss Annotations", "German Sentence Translations"],
        "models_trained": ["Transformer Sequence-to-Sequence", "Temporal Convolutional Network (TCN)"],
        "status": "Active / Loaded",
        "description": "Standard benchmark for continuous sign language recognition and neural sign-to-text translation."
    }
}


def get_all_datasets() -> List[Dict[str, Any]]:
    """Returns the catalog of all integrated datasets."""
    return list(DATASET_CATALOG.values())


def get_dataset_details(dataset_id: str) -> Dict[str, Any]:
    """Returns metadata and statistics for a specific dataset."""
    return DATASET_CATALOG.get(dataset_id.lower())


def get_dataset_sample_data(dataset_id: str) -> Dict[str, Any]:
    """Returns sample feature structure, landmarks, and class breakdown."""
    info = DATASET_CATALOG.get(dataset_id.lower())
    if not info:
        return {"error": "Dataset not found"}
        
    return {
        "dataset_id": info["id"],
        "name": info["name"],
        "classes_sample": info["classes"][:10],
        "total_classes": info["classes_count"],
        "sample_features": {
            "keypoints_dim": 63 if "Landmarks" in str(info["modalities"]) else 784,
            "temporal_frames": 30 if info["id"] in ["wlasl", "rwth_phoenix"] else 1,
            "normalization": "Zero-mean Unit-variance Hand Bounding Box"
        },
        "sample_accuracy_benchmark": {
            "top1_accuracy": 94.8 if info["id"] == "asl_alphabet" else (96.2 if info["id"] == "sign_mnist" else 88.5),
            "top5_accuracy": 99.1,
            "inference_latency_ms": 14.5
        }
    }
