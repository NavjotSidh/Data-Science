import json
import os

import pandas as pd
from sklearn.model_selection import train_test_split
from tensorflow.keras.layers import Conv2D, Dense, Dropout, Flatten, MaxPooling2D
from tensorflow.keras.models import Sequential
from tensorflow.keras.utils import to_categorical

train_path = r"C:\NAVJOT\PYCHARM\CSV\Deep learning\Cnn\train.csv"

df = pd.read_csv(train_path)
X = df.drop("label", axis=1).values
y = df["label"].values

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

# scale to 0-1 and reshape to images
X_train = X_train.astype("float32").reshape(-1, 28, 28, 1) / 255.0
X_test = X_test.astype("float32").reshape(-1, 28, 28, 1) / 255.0
y_train = to_categorical(y_train, 10)
y_test = to_categorical(y_test, 10)

scores = {}

# perceptron
perceptron = Sequential([
    Flatten(input_shape=(28, 28, 1)),
    Dense(10, activation="softmax"),
])
perceptron.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
perceptron.fit(X_train, y_train, epochs=10, batch_size=64, validation_data=(X_test, y_test))
scores["Perceptron"] = round(perceptron.evaluate(X_test, y_test)[1] * 100, 2)

# ann
ann = Sequential([
    Flatten(input_shape=(28, 28, 1)),
    Dense(128, activation="relu"),
    Dense(64, activation="relu"),
    Dense(10, activation="softmax"),
])
ann.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
ann.fit(X_train, y_train, epochs=10, batch_size=64, validation_data=(X_test, y_test))
scores["ANN"] = round(ann.evaluate(X_test, y_test)[1] * 100, 2)

# cnn
cnn = Sequential([
    Conv2D(32, (3, 3), activation="relu", input_shape=(28, 28, 1)),
    MaxPooling2D((2, 2)),
    Conv2D(64, (3, 3), activation="relu"),
    MaxPooling2D((2, 2)),
    Flatten(),
    Dense(128, activation="relu"),
    Dropout(0.5),
    Dense(10, activation="softmax"),
])
cnn.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
cnn.fit(X_train, y_train, epochs=10, batch_size=64, validation_data=(X_test, y_test))
scores["CNN"] = round(cnn.evaluate(X_test, y_test)[1] * 100, 2)

print(scores)

os.makedirs("model", exist_ok=True)
cnn.save("model/cnn_model.keras")
with open("model/metrics.json", "w") as f:
    json.dump(scores, f)