import os
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models, callbacks

# ─── Configuration ────────────────────────────────────────────────────────────
SEQ_LEN = 30          # Number of temporal frames per sample
FEATURE_DIM = 63      # 21 landmarks × (x, y, z)
NUM_CLASSES = 13
EPOCHS = 50
BATCH_SIZE = 32
SAVE_PATH = "app/ai_models/lstm/gesture_model.h5"

GESTURES = [
    "HELLO", "THANK_YOU", "YES", "NO", "WELCOME", "GOOD",
    "PEACE", "OK", "THUMBS_UP", "LOVE", "A", "B", "C"
]


# ─── Data Loading ─────────────────────────────────────────────────────────────
def load_data():
    """
    Replace this function with your real data loader.
    Expected return: X of shape (N, SEQ_LEN, FEATURE_DIM), y of shape (N,) int labels.

    Currently generates synthetic data for standalone validation.
    """
    npy_path = "app/datasets/lstm_sequences.npy"
    labels_path = "app/datasets/lstm_labels.npy"

    if os.path.exists(npy_path) and os.path.exists(labels_path):
        print(f"Loading real dataset from {npy_path}")
        X = np.load(npy_path)
        y = np.load(labels_path)
        return X.astype(np.float32), y.astype(np.int32)

    print("Real dataset not found – using synthetic training data for validation.")
    np.random.seed(42)
    N = 1300  # 100 samples per class
    X = np.random.randn(N, SEQ_LEN, FEATURE_DIM).astype(np.float32)
    # Add class-specific signal so training is non-trivial
    for i in range(NUM_CLASSES):
        mask = np.arange(i * 100, (i + 1) * 100)
        X[mask, :, i * 3:(i + 1) * 3] += (i + 1) * 0.5
    y = np.repeat(np.arange(NUM_CLASSES), 100).astype(np.int32)
    return X, y


# ─── Model Architecture ───────────────────────────────────────────────────────
def build_model():
    inp = layers.Input(shape=(SEQ_LEN, FEATURE_DIM))
    x = layers.Bidirectional(
        layers.LSTM(128, return_sequences=True, dropout=0.2, recurrent_dropout=0.1)
    )(inp)
    x = layers.Bidirectional(
        layers.LSTM(64, dropout=0.2)
    )(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.3)(x)
    out = layers.Dense(NUM_CLASSES, activation="softmax")(x)
    m = models.Model(inputs=inp, outputs=out, name="GestureBiLSTM")
    m.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"]
    )
    m.summary()
    return m


# ─── Training ─────────────────────────────────────────────────────────────────
def main():
    from sklearn.model_selection import train_test_split
    from keras.utils import to_categorical

    X, y = load_data()
    y_cat = to_categorical(y, NUM_CLASSES)

    X_train, X_val, y_train, y_val = train_test_split(
        X, y_cat, test_size=0.2, random_state=42, stratify=y
    )

    print(f"\nTraining BiLSTM: {X_train.shape[0]} train / {X_val.shape[0]} val samples")

    model = build_model()

    cb = [
        callbacks.EarlyStopping(monitor="val_accuracy", patience=8, restore_best_weights=True, verbose=1),
        callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=4, verbose=1),
        callbacks.ModelCheckpoint(SAVE_PATH, monitor="val_accuracy", save_best_only=True, verbose=1)
    ]

    history = model.fit(
        X_train, y_train,
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        validation_data=(X_val, y_val),
        callbacks=cb
    )

    os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)
    model.save(SAVE_PATH)
    print(f"\nBiLSTM model saved to {SAVE_PATH}")

    val_acc = max(history.history.get("val_accuracy", [0]))
    print(f"Best validation accuracy: {val_acc:.4f}")


if __name__ == "__main__":
    main()