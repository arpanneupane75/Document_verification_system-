from django.http import JsonResponse
import os
import json
import subprocess
import torch
from ultralytics import YOLO
import cv2
import numpy as np
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
BASE_DIR = settings.BASE_DIR if hasattr(settings, 'BASE_DIR') else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# === Load YOLOv8 models for fingerprint/logo detection ===
# These are trained weights for front and back side of the citizenship card
# front_model_path = r"/Users/arpanneupane75/Final/test/citizenship/finger/front_best.pt"
# back_model_path = r"/Users/arpanneupane75/Final/test/citizenship/finger/back_best.pt"
front_model_path = os.path.join(BASE_DIR, "test", "citizenship", "finger", "front_best.pt")
back_model_path = os.path.join(BASE_DIR, "test", "citizenship", "finger", "back_best.pt")

front_model = YOLO(front_model_path)  # Model for front-side objects
back_model = YOLO(back_model_path)    # Model for back-side objects (thumb print)

# === Function to detect objects in an image using YOLOv8 ===
def detect_objects(image, model, is_back=False):
    """
    Runs YOLOv8 object detection on the given image using the specified model.
    
    Args:
        image (np.array): Image array (from OpenCV).
        model (YOLO): Loaded YOLO model to use for detection.
        is_back (bool): Flag to determine which labels to use (front vs back).

    Returns:
        dict: A dictionary with object names as keys and 0/1 as values indicating detection.
    """
    results = model(image)  # Perform inference
    detections = {}

    # Define object class labels depending on whether it's the back side
    object_names = ["thumb_print"] if is_back else ["Printed_logo", "Silver_patch", "Stamped_logo"]

    # Initialize all expected objects as "not detected" (0)
    for obj in object_names:
        detections[obj] = 0

    # Iterate through detection results and update detection flags
    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0].item())  # Get predicted class index
            obj_name = object_names[class_id]  # Map to object name
            detections[obj_name] = 1           # Mark as detected

    return detections


# === Main processing function ===
def process_fingerprint(front_image_path, back_image_path):
    """
    Loads the front and back images of the citizenship card,
    performs detection using YOLO models, and returns the results.

    Args:
        front_image_path (str): Path to the front image.
        back_image_path (str): Path to the back image.

    Returns:
        tuple: (front_results, back_results) where each is a dictionary of detections,
               or (None, None) if image loading fails.
    """
    front_img = cv2.imread(front_image_path)  # Load front image
    back_img = cv2.imread(back_image_path)    # Load back image

    if front_img is None or back_img is None:
        print("Error: One or both images could not be loaded.")
        return None, None

    # Run object detection on both images
    front_results = detect_objects(front_img, front_model, is_back=False)
    back_results = detect_objects(back_img, back_model, is_back=True)

    return front_results, back_results
