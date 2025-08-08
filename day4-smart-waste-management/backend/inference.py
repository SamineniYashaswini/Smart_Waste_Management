import tensorflow as tf
import numpy as np
import os
from PIL import Image

BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'user_trained_model.h5')
CLASS_FILE = os.path.join(BASE_DIR, 'models', 'class_names.txt')

# Load class names
if os.path.exists(CLASS_FILE):
    with open(CLASS_FILE, 'r') as f:
        CLASS_NAMES = [line.strip() for line in f.readlines()]
else:
    CLASS_NAMES = ['cardboard', 'glass', 'metal', 'paper', 'plastic', 'trash']

# Load the full model
try:
    model = tf.keras.models.load_model(MODEL_PATH)
    print("✅ Model loaded successfully.")
except Exception as e:
    raise RuntimeError(f"❌ Failed to load model: {e}")

def preprocess_image(image_path):
    img = Image.open(image_path).convert('RGB')
    img = img.resize((224, 224))
    img_array = tf.keras.preprocessing.image.img_to_array(img)
    img_array = tf.expand_dims(img_array, 0) / 255.0
    return img_array

def predict_user_model(image_path):
    img_array = preprocess_image(image_path)
    predictions = model.predict(img_array)
    class_idx = np.argmax(predictions[0])
    class_name = CLASS_NAMES[class_idx]
    confidence = float(predictions[0][class_idx]) * 100
    return class_name, confidence
