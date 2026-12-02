import os
import numpy as np

try:
    import tensorflow as tf
    from tensorflow.keras import layers, models
    HAS_TF = True
except ImportError:
    HAS_TF = False


MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gesture_model.h5")

model = None


GESTURES = [
    "HELLO", "THANK_YOU", "YES", "NO", "WELCOME", "GOOD",
    "PEACE", "OK", "THUMBS_UP", "LOVE", "A", "B", "C"
]


SEQ_LEN = 30
FEATURE_DIM = 63
NUM_CLASSES = len(GESTURES)



def build_lstm_model():

    if not HAS_TF:
        return None


    inp = layers.Input(
        shape=(SEQ_LEN, FEATURE_DIM),
        name="landmark_sequence"
    )


    x = layers.Bidirectional(
        layers.LSTM(
            128,
            return_sequences=True,
            dropout=0.2,
            recurrent_dropout=0
        )
    )(inp)


    x = layers.Bidirectional(
        layers.LSTM(
            64,
            dropout=0.2,
            recurrent_dropout=0
        )
    )(x)


    x = layers.Dense(
        128,
        activation="relu"
    )(x)


    x = layers.Dropout(0.3)(x)


    output = layers.Dense(
        NUM_CLASSES,
        activation="softmax"
    )(x)


    lstm_model = models.Model(
        inputs=inp,
        outputs=output,
        name="GestureBiLSTM"
    )


    lstm_model.compile(
        optimizer=tf.keras.optimizers.Adam(
            learning_rate=0.001
        ),
        loss="categorical_crossentropy",
        metrics=["accuracy"]
    )


    return lstm_model





def load_lstm_model():

    global model


    if model is not None:
        return model


    if not HAS_TF:
        print("TensorFlow unavailable.")
        return None



    if os.path.exists(MODEL_PATH):

        try:

            model = tf.keras.models.load_model(
                MODEL_PATH,
                compile=False
            )

            print(
                "LSTM model loaded successfully from disk."
            )

            return model


        except Exception as e:

            print(
                f"LSTM loading failed: {e}"
            )


    print(
        "LSTM model not found. Creating untrained BiLSTM model."
    )


    model = build_lstm_model()


    return model





def _landmarks_to_vector(landmarks):


    if isinstance(landmarks[0], list):
        hand = landmarks[0]
    else:
        hand = landmarks


    vector = []


    if (
        isinstance(hand, list)
        and len(hand)>0
        and isinstance(hand[0], dict)
    ):


        for lm in hand[:21]:

            vector.extend([
                lm.get("x",0.0),
                lm.get("y",0.0),
                lm.get("z",0.0)
            ])


    else:

        vector = list(hand[:FEATURE_DIM])


    while len(vector)<FEATURE_DIM:
        vector.append(0.0)


    return np.array(
        vector[:FEATURE_DIM],
        dtype=np.float32
    )





def predict_lstm(landmarks):


    if not landmarks:

        return {
            "gesture":"UNKNOWN",
            "confidence":0.0,
            "architecture":"Bidirectional LSTM"
        }



    try:

        frame = _landmarks_to_vector(
            landmarks
        )

    except Exception:

        frame = np.zeros(
            FEATURE_DIM,
            dtype=np.float32
        )



    sequence = np.tile(
        frame,
        (SEQ_LEN,1)
    )


    sequence = np.expand_dims(
        sequence,
        axis=0
    )



    lstm = load_lstm_model()



    if lstm is not None:

        try:

            prediction = lstm.predict(
                sequence,
                verbose=0
            )[0]


            index = int(
                np.argmax(prediction)
            )


            confidence = float(
                np.max(prediction)
            ) * 100



            return {

                "gesture":
                    GESTURES[index],

                "confidence":
                    round(confidence,2),

                "architecture":
                    "Bidirectional LSTM",

                "probabilities":
                {
                    GESTURES[i]:
                    float(prediction[i])
                    for i in range(NUM_CLASSES)
                }
            }


        except Exception as e:

            print(
                f"LSTM prediction error: {e}"
            )



    return {

        "gesture":"UNKNOWN",

        "confidence":0.0,

        "architecture":
            "BiLSTM unavailable"

    }