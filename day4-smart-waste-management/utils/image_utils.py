from PIL import Image
import os

def load_image(image_file):
    return Image.open(image_file)

def save_temp_image(img, path="temp_img.png"):
    img.save(path)
    return path
