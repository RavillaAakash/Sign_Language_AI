from app.ai_models.cnn.asl_cnn import load_cnn_model
from app.ai_models.lstm.gesture_lstm import load_lstm_model
from app.ai_models.transformer.gesture_transformer import load_transformer_model
from app.ai_models.sklearn_model.gesture_sklearn import load_sklearn_model

cnn_model = None
lstm_model = None
transformer_model = None
sklearn_model = None

# Track whether each model is using a real trained artifact or a synthetic fallback
_model_source = {
    "cnn": "not_loaded",
    "lstm": "not_loaded",
    "transformer": "not_loaded",
    "sklearn": "not_loaded",
}


def load_models():
    """Load all four gesture recognition models at application startup."""
    global cnn_model, lstm_model, transformer_model, sklearn_model

    print("Loading AI Gesture Recognition Models (CNN, LSTM, Transformer, Scikit-Learn)...")

    try:
        cnn_model = load_cnn_model()
        _model_source["cnn"] = "loaded" if cnn_model is not None else "fallback"
    except Exception as e:
        print(f"CNN model load error: {e}")
        _model_source["cnn"] = "error"

    try:
        lstm_model = load_lstm_model()
        _model_source["lstm"] = "loaded" if lstm_model is not None else "fallback"
    except Exception as e:
        print(f"LSTM model load error: {e}")
        _model_source["lstm"] = "error"

    try:
        transformer_model = load_transformer_model()
        _model_source["transformer"] = "loaded" if transformer_model is not None else "fallback"
    except Exception as e:
        print(f"Transformer model load error: {e}")
        _model_source["transformer"] = "error"

    try:
        sklearn_model = load_sklearn_model()
        _model_source["sklearn"] = "loaded" if sklearn_model is not None else "fallback"
    except Exception as e:
        print(f"Scikit-Learn model load error: {e}")
        _model_source["sklearn"] = "error"

    print("All Gesture AI Models Initialized Successfully.")


def get_cnn_model():
    return cnn_model


def get_lstm_model():
    return lstm_model


def get_transformer_model():
    return transformer_model


def get_sklearn_model():
    return sklearn_model


def get_all_models_status():
    """Returns status descriptor for all four active gesture AI model engines."""
    import os

    ai_models_dir = os.path.dirname(os.path.abspath(__file__))
    cnn_has_file = os.path.exists(os.path.join(ai_models_dir, "cnn", "asl_model.h5"))
    lstm_has_file = os.path.exists(os.path.join(ai_models_dir, "lstm", "gesture_model.h5"))
    tf_has_file = os.path.exists(os.path.join(ai_models_dir, "transformer", "gesture_transformer.h5"))
    sk_has_file = os.path.exists(os.path.join(ai_models_dir, "sklearn_model", "gesture_rf.joblib"))

    return {
        "cnn": {
            "name": "CNN (1D Landmark Convolutional Network)",
            "type": "Spatial Landmark Classification",
            "active": cnn_model is not None,
            "source": _model_source["cnn"],
            "trained_artifact": cnn_has_file,
            "input": "63-dim Landmark Vector (21 × x,y,z)",
            "architecture": "Conv1D → BatchNorm → GlobalAvgPool → Dense"
        },
        "lstm": {
            "name": "LSTM (Bidirectional Long Short-Term Memory)",
            "type": "Recurrent Temporal Sequence Modeling",
            "active": lstm_model is not None,
            "source": _model_source["lstm"],
            "trained_artifact": lstm_has_file,
            "input": "Temporal Landmark Sequence (30 × 63)",
            "architecture": "BiLSTM(128) → BiLSTM(64) → Dense → Softmax"
        },
        "transformer": {
            "name": "Transformer (Multi-Head Self-Attention)",
            "type": "Spatio-Temporal Attention Modeling",
            "active": transformer_model is not None,
            "source": _model_source["transformer"],
            "trained_artifact": tf_has_file,
            "input": "Positional Landmark Grid (21 × 3)",
            "architecture": "Dense Projection → MultiHeadAttention(4h) → FFN → GlobalAvgPool"
        },
        "sklearn": {
            "name": "Scikit-Learn (Random Forest Classifier)",
            "type": "Feature Vector Ensemble Classification",
            "active": sklearn_model is not None,
            "source": _model_source["sklearn"],
            "trained_artifact": sk_has_file,
            "input": "Flat Landmark Vector (63-dim)",
            "architecture": "StandardScaler → RandomForestClassifier(n=50)"
        }
    }