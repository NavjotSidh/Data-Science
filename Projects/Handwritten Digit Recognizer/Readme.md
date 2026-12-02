# Handwritten Digit Recognizer

A small deep learning project where you draw a digit (0-9) with your mouse and a CNN predicts what it is, along with how confident it is. Built with TensorFlow/Keras and Streamlit.

![Prediction of a drawn 5](screenshots/01_prediction_5.png)

## What it does

- Draw a digit on a black canvas in the browser
- The drawing is cropped, resized and centered the same way MNIST images are
- The CNN returns the predicted digit and a probability for each class (0-9)

## Models

I trained three models on the same data to see how much the architecture matters. The data is the Kaggle Digit Recognizer set (42,000 images), with 80% used for training and 20% for testing.

| Model      | Test accuracy |
|------------|---------------|
| Perceptron | 91.82%        |
| ANN        | 96.74%        |
| CNN        | 98.95%        |

The CNN is two Conv2D + MaxPooling blocks, then a Dense layer with dropout, and a softmax output. It is the one used in the app.

![Training output](screenshots/04_training_results.png)

## Screenshots

| Another digit | Messy handwriting                                       |
|---|---------------------------------------------------------|
| ![8](screenshots/02_prediction_8.png) | ![messy 5](screenshots/03_messy_five_47_confidence.png) |

The model is much less sure about sloppy digits. The 5 on the right only gets about 47% confidence.

## Run it yourself

1. Clone the repo and install the requirements

```
git clone https://github.com/YOUR-USERNAME/Handwritten-Digit-Recognizer.git
cd Handwritten-Digit-Recognizer
pip install -r requirements.txt
```

2. Start the app. The trained model is already in the `model` folder, so you don't need to train anything.

```
streamlit run App.py
```

### Retraining (optional)

Download `train.csv` from the [Kaggle Digit Recognizer competition](https://www.kaggle.com/competitions/digit-recognizer) and put it in the project folder, then run:

```
python train_model.py
```

This overwrites the saved model and the accuracies shown in the app.

## Project structure

```
App.py             streamlit app
train_model.py     trains the perceptron, ANN and CNN
requirements.txt
model/             saved CNN and test accuracies
screenshots/       images used in this README
```

## Notes

- `streamlit-drawable-canvas` and Streamlit versions need to match. The versions in `requirements.txt` work together; newer Streamlit releases can break the canvas.
- TensorFlow works best on Python 3.10 to 3.12.

## Things I want to try next

- Data augmentation (shifts, small rotations) to handle unusual handwriting better
- Deploying it so it can be tried without installing anything
