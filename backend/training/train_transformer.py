import os
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models, callbacks


# ─── Configuration ────────────────────────────────────────────────────────────
NUM_LANDMARKS = 21
LANDMARK_DIM = 3          # x, y, z
NUM_CLASSES = 13
EPOCHS = 60
BATCH_SIZE = 32
SAVE_PATH = "app/ai_models/transformer/gesture_transformer.h5"

GESTURES = [
    "HELLO", "THANK_YOU", "YES", "NO", "WELCOME", "GOOD",
    "PEACE", "OK", "THUMBS_UP", "LOVE", "A", "B", "C"
]


# ─── Data Loading ─────────────────────────────────────────────────────────────
def load_data():
    """
    Replace with your real data loader.
    Expected return: X of shape (N, 21, 3), y of shape (N,) int labels.
    """
    npy_path = "app/datasets/transformer_landmarks.npy"
    labels_path = "app/datasets/transformer_labels.npy"

    if os.path.exists(npy_path) and os.path.exists(labels_path):
        print(f"Loading real dataset from {npy_path}")
        X = np.load(npy_path).reshape(-1, NUM_LANDMARKS, LANDMARK_DIM)
        y = np.load(labels_path)
        return X.astype(np.float32), y.astype(np.int32)

    print("Real dataset not found – using synthetic training data for validation.")
    np.random.seed(42)
    N = 1300
    X = np.random.randn(N, NUM_LANDMARKS, LANDMARK_DIM).astype(np.float32)
    # Inject class signal: each gesture class has a distinct landmark offset pattern
    for i in range(NUM_CLASSES):
        mask = np.arange(i * 100, (i + 1) * 100)
        X[mask, i % NUM_LANDMARKS, :] += (i + 1) * 0.6
    y = np.repeat(np.arange(NUM_CLASSES), 100).astype(np.int32)
    return X, y


# ─── Model Architecture ───────────────────────────────────────────────────────
def build_model():
    inp = layers.Input(shape=(NUM_LANDMARKS, LANDMARK_DIM))

    # Dense projection to embedding space
    x = layers.Dense(64, activation="relu")(inp)

    # Multi-Head Self-Attention block
    attn_out = layers.MultiHeadAttention(num_heads=4, key_dim=16)(x, x)
    x = layers.Add()([x, attn_out])
    x = layers.LayerNormalization()(x)

    # Position-wise Feed-Forward Network
    ffn = layers.Dense(128, activation="relu")(x)
    ffn = layers.Dense(64)(ffn)
    x = layers.Add()([x, ffn])
    x = layers.LayerNormalization()(x)

    # Second attention block for deeper feature extraction
    attn_out2 = layers.MultiHeadAttention(num_heads=4, key_dim=16)(x, x)
    x = layers.Add()([x, attn_out2])
    x = layers.LayerNormalization()(x)

    # Classifier head
    x = layers.GlobalAveragePooling1D()(x)
    x = layers.Dropout(0.25)(x)
    x = layers.Dense(64, activation="relu")(x)
    out = layers.Dense(NUM_CLASSES, activation="softmax")(x)

    m = models.Model(inputs=inp, outputs=out, name="GestureTransformer")
    m.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=5e-4),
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

    print(f"\nTraining Transformer: {X_train.shape[0]} train / {X_val.shape[0]} val samples")

    model = build_model()

    cb = [
        callbacks.EarlyStopping(monitor="val_accuracy", patience=10, restore_best_weights=True, verbose=1),
        callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=5, verbose=1),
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
    print(f"\nTransformer model saved to {SAVE_PATH}")

    val_acc = max(history.history.get("val_accuracy", [0]))
    print(f"Best validation accuracy: {val_acc:.4f}")


if __name__ == "__main__":
    main()
