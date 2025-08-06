
# from django.http import JsonResponse
# import os
# import json
# import subprocess
# import torch
# from ultralytics import YOLO
# import cv2
# import numpy as np
# from django.shortcuts import render
# from django.views.decorators.csrf import csrf_exempt

# # Load YOLOv8 models
# front_model_path = r"/Users/arpanneupane75/Final/test/citizenship/finger/front_best2.pt"
# back_model_path = r"/Users/arpanneupane75/Final/test/citizenship/finger/back_best2.pt"

# front_model = YOLO(front_model_path)
# back_model = YOLO(back_model_path)

# # Function to process images with YOLO model
# def detect_objects(image, model, is_back=False):
#     results = model(image)
#     detections = {}

#     # Define object names based on the model type
#     object_names = ["thumb_print"] if is_back else ["Printed_logo", "Silver_patch", "Stamped_logo"]

#     # Initialize object presence to 0
#     for obj in object_names:
#         detections[obj] = 0

#     # Process detection results
#     for result in results:
#         for box in result.boxes:
#             class_id = int(box.cls[0].item())  # Get detected class ID
#             obj_name = object_names[class_id]  # Map class ID to object name
#             detections[obj_name] = 1  # Mark object as found

#     return detections


# def process_fingerprint(front_image_path, back_image_path):
#     """Processes fingerprint detection and returns results."""
#     front_img = cv2.imread(front_image_path)
#     back_img = cv2.imread(back_image_path)

#     if front_img is None or back_img is None:
#         print("Error: One or both images could not be loaded.")
#         return None, None

#     front_results = detect_objects(front_img, front_model, is_back=False)
#     back_results = detect_objects(back_img, back_model, is_back=True)

#     return front_results, back_results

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

# Load YOLOv8 models
front_model_path = r"/Users/arpanneupane75/Final/test/citizenship/finger/front_best.pt"
back_model_path = r"/Users/arpanneupane75/Final/test/citizenship/finger/back_best.pt"

front_model = YOLO(front_model_path)
back_model = YOLO(back_model_path)

# Function to process images with YOLO model
def detect_objects(image, model, is_back=False):
    results = model(image)
    detections = {}

    # Define object names based on the model type
    object_names = ["thumb_print"] if is_back else ["Printed_logo", "Silver_patch", "Stamped_logo"]

    # Initialize object presence to 0
    for obj in object_names:
        detections[obj] = 0

    # Process detection results
    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0].item())  # Get detected class ID
            obj_name = object_names[class_id]  # Map class ID to object name
            detections[obj_name] = 1  # Mark object as found

    return detections


def process_fingerprint(front_image_path, back_image_path):
    """Processes fingerprint detection and returns results."""
    front_img = cv2.imread(front_image_path)
    back_img = cv2.imread(back_image_path)

    if front_img is None or back_img is None:
        print("Error: One or both images could not be loaded.")
        return None, None

    front_results = detect_objects(front_img, front_model, is_back=False)
    back_results = detect_objects(back_img, back_model, is_back=True)

    return front_results, back_results
