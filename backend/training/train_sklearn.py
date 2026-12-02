"""
train_sklearn.py
────────────────
Trains a Scikit-Learn Random Forest gesture classifier
on 63-dimensional flat landmark vectors.
Saves the trained pipeline to: app/ai_models/sklearn_model/gesture_rf.joblib

Usage (from the backend/ directory):
    python -m training.train_sklearn

Data format:
    Each sample is a flat array of length 63 (21 landmarks × x, y, z).
    Replace the synthetic data section with your real dataset loader.
"""

import os
import numpy as np
import joblib

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix


# ─── Configuration ────────────────────────────────────────────────────────────
FEATURE_DIM = 63      # 21 landmarks × (x, y, z)
NUM_CLASSES = 13
SAVE_PATH = "app/ai_models/sklearn_model/gesture_rf.joblib"

GESTURES = [
    "HELLO", "THANK_YOU", "YES", "NO", "WELCOME", "GOOD",
    "PEACE", "OK", "THUMBS_UP", "LOVE", "A", "B", "C"
]


# ─── Data Loading ─────────────────────────────────────────────────────────────
def load_data():
    """
    Replace with your real data loader.
    Expected return: X of shape (N, 63), y of shape (N,) int labels.
    """
    npy_path = "app/datasets/sklearn_landmarks.npy"
    labels_path = "app/datasets/sklearn_labels.npy"

    if os.path.exists(npy_path) and os.path.exists(labels_path):
        print(f"Loading real dataset from {npy_path}")
        X = np.load(npy_path).reshape(-1, FEATURE_DIM)
        y = np.load(labels_path)
        return X.astype(np.float32), y.astype(np.int32)

    print("Real dataset not found – using synthetic training data for validation.")
    np.random.seed(42)
    N = 1300
    X = np.random.randn(N, FEATURE_DIM).astype(np.float32)
    # Inject class-discriminative signal
    for i in range(NUM_CLASSES):
        mask = np.arange(i * 100, (i + 1) * 100)
        X[mask, i * 3:(i + 1) * 3] += (i + 1) * 0.7
    y = np.repeat(np.arange(NUM_CLASSES), 100).astype(np.int32)
    return X, y


# ─── Training ─────────────────────────────────────────────────────────────────
def main():
    X, y = load_data()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"\nTraining Random Forest: {X_train.shape[0]} train / {X_test.shape[0]} test samples")

    pipeline = make_pipeline(
        StandardScaler(),
        RandomForestClassifier(
            n_estimators=200,
            max_depth=None,
            min_samples_split=2,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1
        )
    )

    # 5-fold cross-validation on training set
    cv_scores = cross_val_score(pipeline, X_train, y_train, cv=5, scoring="accuracy")
    print(f"5-Fold CV Accuracy: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    # Final fit on full training set
    pipeline.fit(X_train, y_train)

    # Evaluation
    y_pred = pipeline.predict(X_test)
    test_acc = (y_pred == y_test).mean()
    print(f"\nTest Accuracy: {test_acc:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=GESTURES))

    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    print("Confusion Matrix:\n", cm)

    # Save pipeline artifact
    os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)
    joblib.dump(pipeline, SAVE_PATH)
    print(f"\nRandom Forest pipeline saved to {SAVE_PATH}")

    # Feature importance (top 10)
    rf = pipeline.named_steps["randomforestclassifier"]
    importances = rf.feature_importances_
    top_idx = np.argsort(importances)[::-1][:10]
    print("\nTop 10 landmark features by importance:")
    for rank, fi in enumerate(top_idx, 1):
        lm_idx = fi // 3
        coord = ["x", "y", "z"][fi % 3]
        print(f"  {rank}. Landmark {lm_idx} ({coord}) → importance: {importances[fi]:.4f}")


if __name__ == "__main__":
    main()
