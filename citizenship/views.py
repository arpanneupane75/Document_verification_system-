# views.py
import os
import json
import time
import subprocess
import logging
import cv2
import numpy as np
import torch

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.core.exceptions import ValidationError
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required

from ultralytics import YOLO

from .forms import CitizenshipForm, LoginForm, UserRegistrationForm, CitizenshipDetailForm
from .models import User, CitizenshipDetail, VerificationScore

# -------------------- STATIC VIEWS --------------------

def index(request):
    return render(request, 'index.html')

def verify(request):
    return render(request, 'verify.html')

def idcard(request):
    return render(request, 'idcard.html')

def results(request):
    """Renders results page with ML and camera session data."""
    try:
        ml_data = request.session.get('ml_data')
        camera_data = request.session.get('camera_data')

        if ml_data is None or camera_data is None:
            return render(request, 'error.html', {'message': 'Data not found in session.'})

        # Parse JSON strings if necessary
        if isinstance(ml_data, str):
            ml_data = json.loads(ml_data)
        if isinstance(camera_data, str):
            camera_data = json.loads(camera_data)

        return render(request, 'results.html', {
            'ml_data': ml_data,
            'camera_data': camera_data,
        })

    except Exception as e:
        return render(request, 'error.html', {'message': f"Unexpected error: {e}"})


# -------------------- IMAGE HANDLING --------------------

def validate_image(image):
    """Ensure uploaded file is a supported image and within size limits."""
    if not image.name.endswith(('.png', '.jpg', '.jpeg')):
        raise ValidationError('Invalid file type. Only PNG, JPG, and JPEG are allowed.')
    if image.size > 5 * 1024 * 1024:
        raise ValidationError('File size exceeds the 5MB limit.')

def handle_uploaded_file(file, user, filename_prefix):
    """Save uploaded image to user-specific folder with timestamp."""
    timestamp = int(time.time())
    filename = f"{filename_prefix}_{user.id}_{timestamp}.jpg"
    filepath = os.path.join('citizenship_documents', str(user.id), filename)
    fs = FileSystemStorage(location=settings.MEDIA_ROOT)
    return fs.save(filepath, file)


# -------------------- FORM HANDLING --------------------

@login_required
def citizenship_details(request):
    """Handles form submission and image upload for citizenship verification."""
    citizenship_detail, _ = CitizenshipDetail.objects.get_or_create(user=request.user)
    form = CitizenshipDetailForm(instance=citizenship_detail)

    if request.method == 'POST':
        form = CitizenshipDetailForm(request.POST, request.FILES, instance=citizenship_detail)
        if form.is_valid():
            try:
                # Validate and save images
                front_photo = request.FILES.get('front_image')
                back_photo = request.FILES.get('back_image')

                if front_photo:
                    validate_image(front_photo)
                    citizenship_detail.front_image = handle_uploaded_file(front_photo, request.user, "front")
                if back_photo:
                    validate_image(back_photo)
                    citizenship_detail.back_image = handle_uploaded_file(back_photo, request.user, "back")

                form.save()
                messages.success(request, 'Citizenship details submitted successfully')
                return redirect('users:dashboard')

            except ValidationError as e:
                messages.error(request, f'Validation failed: {str(e)}')

        else:
            messages.error(request, 'Please correct the errors below.')

    return render(request, 'users/citizenship_details.html', {'form': form})


# -------------------- YOLO FINGERPRINT DETECTION --------------------

# Load YOLOv8 models (adjust path as needed)
front_model = YOLO(r"/Users/arpanneupane75/Final/test/citizenship/finger/front_best.pt")
back_model = YOLO(r"/Users/arpanneupane75/Final/test/citizenship/finger/back_best.pt")

def detect_objects(image, model, is_back=False):
    """Run YOLO detection and return detected objects."""
    results = model(image)
    object_names = ["thumb print"] if is_back else ["Printed_logo", "Silver_patch", "Stamped_logo"]
    detections = {name: 0 for name in object_names}

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0].item())
            obj_name = object_names[class_id]
            detections[obj_name] = 1

    return detections

def process_fingerprint(front_image_path, back_image_path):
    """Detect security features in front and back of document."""
    front_img = cv2.imread(front_image_path)
    back_img = cv2.imread(back_image_path)

    if front_img is None or back_img is None:
        print("Error: One or both images could not be loaded.")
        return None, None

    front_results = detect_objects(front_img, front_model, is_back=False)
    back_results = detect_objects(back_img, back_model, is_back=True)
    return front_results, back_results


# -------------------- DOCUMENT PROCESSING --------------------

@csrf_exempt
def process_document(request, document_type):
    """Handles JSON API request for document verification."""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method. Use POST.'}, status=400)

    try:
        data = json.loads(request.body.decode('utf-8'))
        print(f"Received data for {document_type}: {data}")

        # Define paths
        base_dir = "/Users/arpanneupane75/Final/test/citizenship/document_verification/inference"
        input_dir = os.path.join(base_dir, 'input')
        document_dir = os.path.join(input_dir, 'citizenship')
        images_dir = os.path.join(input_dir, 'images')

        os.makedirs(document_dir, exist_ok=True)
        os.makedirs(images_dir, exist_ok=True)

        # Paths to files
        front_image_path = os.path.join(document_dir, 'front.jpg')
        back_image_path = os.path.join(document_dir, 'back.jpg')
        validation_image_path = os.path.join(images_dir, 'validation_image.jpg')
        document_data_path = os.path.join(images_dir, f'{document_type}_data.json')

        # Save input data to JSON file
        with open(document_data_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        # Build command to run backend_use.py
        script_path = os.path.join(base_dir, 'backend_use.py')
        language = data.get("language", "np" if document_type == "citizenship" else "en")
        command = [
            'python3', script_path,
            '--front_image', front_image_path,
            '--back_image', back_image_path,
            '--validation_image', validation_image_path,
            '--document_data_json', document_data_path,
            '--language', language,
            '--document_type', document_type,
            '--output_dir', document_dir
        ]

        print(f"Executing command: {command}")
        result = subprocess.run(command, capture_output=True, text=True)

        if result.returncode != 0:
            print("Subprocess stderr:", result.stderr)
            return JsonResponse({'success': False, 'message': 'Document processing script failed.', 'stderr': result.stderr})

        # Load ML results
        ml_data_path = os.path.join(document_dir, 'ml_data.json')
        with open(ml_data_path, 'r') as f:
            ml_data = json.load(f)

        # Detect fingerprints
        fingerprint_data = {}
        if document_type == "citizenship":
            front_results, back_results = process_fingerprint(front_image_path, back_image_path)
            if front_results and back_results:
                fingerprint_data = {
                    "front_image_detection": front_results,
                    "back_image_detection": back_results
                }
                with open(os.path.join(document_dir, "finger_print.json"), 'w') as f:
                    json.dump(fingerprint_data, f, indent=3)
                ml_data['fingerprint_data'] = fingerprint_data

        # Load camera data
        camera_data_path = os.path.join(images_dir, 'camera_data.json')
        with open(camera_data_path, 'r') as f:
            camera_data = json.load(f)

        # Save to session
        request.session['ml_data'] = ml_data
        request.session['camera_data'] = camera_data

        return JsonResponse({
            'success': True,
            'redirect': True,
            'redirect_url': '/results/',
            'message': "Data successfully processed and stored."
        })

    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': 'Invalid JSON in request body'})
    except FileNotFoundError as e:
        return JsonResponse({'success': False, 'message': f'Missing file: {e}'})
    except Exception as e:
        import traceback
        print("Unexpected exception:", traceback.format_exc())
        return JsonResponse({'success': False, 'message': f"Unexpected error: {str(e)}"})


# Aliases for routing
def submit_data(request):
    return process_document(request, 'citizenship')

def submit_idcard_data(request):
    return process_document(request, 'idcard')
