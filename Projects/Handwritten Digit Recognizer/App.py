import inspect
import json
import os

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image
from streamlit_drawable_canvas import st_canvas
from tensorflow.keras.models import load_model

st.set_page_config(page_title="Digit Recognizer", layout="wide")

st.markdown("""
<style>
header {visibility: hidden;}
.block-container {padding-top: 1rem; max-width: 1200px;}
.big-digit {
    font-size: 120px;
    font-weight: bold;
    text-align: center;
    border: 2px solid #888;
    border-radius: 8px;
    padding: 5px 0;
    margin-bottom: 10px;
}
div[data-testid="stMetricValue"] {font-size: 2.2rem;}
</style>
""", unsafe_allow_html=True)

# newer versions of the canvas package need this to give back the image
extra = {}
params = inspect.signature(st_canvas).parameters
if "return_image_data" in params:
    extra["return_image_data"] = True


@st.cache_resource
def get_model():
    return load_model("model/cnn_model.keras")


def prepare(img):
    # img is the 280x280 drawing, white on black
    gray = img[:, :, :3].mean(axis=2).astype("uint8")
    ys, xs = np.where(gray > 20)
    if len(xs) == 0:
        return None

    # crop around the digit and fit it in 20x20 like mnist
    digit = gray[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = digit.shape
    scale = 20 / max(h, w)
    new_w = max(1, int(w * scale))
    new_h = max(1, int(h * scale))
    digit = np.array(Image.fromarray(digit).resize((new_w, new_h)))

    out = np.zeros((28, 28), dtype="uint8")
    top = (28 - new_h) // 2
    left = (28 - new_w) // 2
    out[top:top + new_h, left:left + new_w] = digit

    # move the digit so its center of mass is in the middle
    total = out.sum()
    cy = (out.sum(axis=1) * np.arange(28)).sum() / total
    cx = (out.sum(axis=0) * np.arange(28)).sum() / total
    out = np.roll(out, (round(13.5 - cy), round(13.5 - cx)), axis=(0, 1))

    return out.astype("float32").reshape(1, 28, 28, 1) / 255.0


st.title("Handwritten Digit Recognizer")
st.write("Draw a digit from 0 to 9 and the CNN will guess what it is.")

col1, col2 = st.columns(2, gap="large")

with col1:
    st.subheader("Draw here")
    canvas = st_canvas(
        **extra,
        fill_color="rgba(0, 0, 0, 0)",
        stroke_width=22,
        stroke_color="white",
        background_color="black",
        height=340,
        width=340,
        drawing_mode="freedraw",
        key="canvas",
    )
    st.caption("Use the bin icon below the canvas to clear it.")

with col2:
    st.subheader("Prediction")

    x = None
    if canvas.image_data is not None:
        img = Image.fromarray(canvas.image_data.astype("uint8")).resize((280, 280))
        x = prepare(np.array(img))

    if x is None:
        st.markdown('<div class="big-digit">?</div>', unsafe_allow_html=True)
        st.write("Nothing drawn yet")
    else:
        probs = get_model().predict(x, verbose=0)[0]
        pred = int(np.argmax(probs))
        st.markdown(f'<div class="big-digit">{pred}</div>', unsafe_allow_html=True)
        st.write(f"Confidence: **{probs[pred] * 100:.1f}%**")
        chart = pd.DataFrame({"probability (%)": probs * 100},
                             index=[str(i) for i in range(10)])
        st.bar_chart(chart, height=200)

if os.path.exists("model/metrics.json"):
    with open("model/metrics.json") as f:
        scores = json.load(f)
    st.subheader("Test accuracy")
    cols = st.columns(len(scores))
    for c, (name, acc) in zip(cols, scores.items()):
        c.metric(name, f"{acc}%")

st.caption("TensorFlow / Keras, Streamlit, MNIST dataset")