from django.shortcuts import render
import re
import os
import json
import time
import subprocess
import tempfile


import logging



from django.conf import settings
from django.contrib import messages

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage

from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt

from .forms import CitizenshipForm, LoginForm, UserRegistrationForm, CitizenshipDetailForm
from .models import User, CitizenshipDetail, VerificationScore


def index(request):
    return render(request, 'index.html')

def verify(request):
    return render(request, 'verify.html')
def idcard(request):
    return render(request, 'idcard.html')
# Function to handle file upload
def handle_uploaded_file(file, user, filename_prefix):
   """
   Handles the file upload and saving, including validation, error handling, and file naming.
   """
   # Build the file path
   timestamp = int(time.time())
   filename = f"{filename_prefix}_{user.id}_{timestamp}.jpg"

   # Build the file path
   filepath = os.path.join('citizenship_documents', str(user.id), filename)

   # Get the FileSystemStorage
   fs = FileSystemStorage(location=settings.MEDIA_ROOT)

   # Save the files
   filename = fs.save(filepath, file)
   return filename


# Define the validate_image function
def validate_image(image):
    if not image.name.endswith(('.png', '.jpg', '.jpeg')):
        raise ValidationError('Invalid file type. Only .png, .jpg, and .jpeg are allowed.')
    if image.size > 5 * 1024 * 1024:
        raise ValidationError('File size exceeds the limit of 5MB.')

# Citizenship Details View
@login_required
def citizenship_details(request):
    """Handles submission of citizenship details, including images."""
    citizenship_detail, _ = CitizenshipDetail.objects.get_or_create(user=request.user)
    form = CitizenshipDetailForm(instance=citizenship_detail)  # Initialize the form

    if request.method == 'POST':
        form = CitizenshipDetailForm(request.POST, request.FILES, instance=citizenship_detail)
        if form.is_valid():
            try:
                # Save Files
                front_photo = request.FILES.get('front_image')
                back_photo = request.FILES.get('back_image')

                front_filename = None  # Initialize front_filename
                back_filename = None  # Initialize back_filename

                if front_photo:
                    validate_image(front_photo)  # Validate front image
                    front_filename = handle_uploaded_file(front_photo, request.user, "front")

                if back_photo:
                    validate_image(back_photo)  # Validate back image
                    back_filename = handle_uploaded_file(back_photo, request.user, "back")

                # Now update database even if some files are missing
                if front_filename:
                    citizenship_detail.front_image = front_filename
                if back_filename:
                    citizenship_detail.back_image = back_filename

                # Save data to data model
                form.save()
                
                # Save other changes
                citizenship_detail.save()
                messages.success(request, 'Citizenship details submitted successfully')
                return redirect('users:dashboard')

            except ValidationError as e:
                messages.error(request, f'Validation failed: {str(e)}')
                return render(request, 'users/citizenship_details.html', {'form': form})

        else:
            messages.error(request, 'Please correct the errors below.')
            return render(request, 'users/citizenship_details.html', {'form': form})

    return render(request, 'users/citizenship_details.html', {'form': form})
# ##Original 
# import json
# import subprocess
# import re
# from django.conf import settings
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.shortcuts import render

# def submit_data(request):
#     return process_document(request, 'citizenship')

# def submit_idcard_data(request):
#     return process_document(request, 'idcard')
# @csrf_exempt
# def process_document(request, document_type):
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body.decode('utf-8'))
#             print(f"Received data for {document_type}: {data}")

#             # Base directory (Keep all data inside 'citizenship')
#             base_inference_dir = "/Users/arpanneupane75/Downloads/test - Copy/test/citizenship/document verification/inference"
#             input_dir = os.path.join(base_inference_dir, 'input')
#             os.makedirs(input_dir, exist_ok=True)

#             # Store everything inside 'citizenship' folder
#             document_dir = os.path.join(input_dir, 'citizenship')  # Always 'citizenship'
#             os.makedirs(document_dir, exist_ok=True)

#             # File paths (all inside 'citizenship')
#             front_image_path = os.path.join(document_dir, 'front.jpg')
#             back_image_path = os.path.join(document_dir, 'back.jpg')
#             document_data_path = os.path.join(document_dir, f'{document_type}_data.json')  # Store JSON with doc type

#             # Validation image path (remains in 'images')
#             validation_dir = os.path.join(input_dir, 'images')
#             os.makedirs(validation_dir, exist_ok=True)
#             validation_image_path = os.path.join(validation_dir, 'validation_image.jpg')

#             # Save JSON data inside citizenship folder
#             with open(document_data_path, 'w', encoding='utf-8') as f:
#                 json.dump(data, f, indent=4, ensure_ascii=False)

#             # Construct the command for backend_use.py
#             script_path = os.path.join(base_inference_dir, 'backend_use.py')

#             command = [
#                 'python3',
#                 script_path,
#                 '--front_image', front_image_path,
#                 '--back_image', back_image_path,
#                 '--validation_image', validation_image_path,
#                 '--document_data_json', document_data_path,
#                 '--language', data.get("language", "np"),
#                 '--document_type', document_type,
#             ]

#             print(f"Executing command: {command}")
#             result = subprocess.run(command, capture_output=True, text=True)

#             if result.returncode != 0:
#                 return JsonResponse({'success': False, 'message': f"Error running backend_use.py: {result.stderr}"})

#             # Parse output JSON
#             try:
#                 ml_data = json.loads(result.stdout)
#                 if "error" in ml_data:
#                     return JsonResponse({'success': False, 'message': ml_data["error"]})
#             except json.JSONDecodeError:
#                 return JsonResponse({'success': False, 'message': 'Error decoding JSON from backend_use.py output'})

#             # Load camera_data from file
#             camera_data_path = os.path.join(validation_dir, 'camera_data.json')
#             try:
#                 with open(camera_data_path, 'r') as f:
#                     camera_data = json.load(f)
#             except FileNotFoundError:
#                 return JsonResponse({'success': False, 'message': 'Camera data file not found'})

#             # Store data in session
#             request.session['ml_data'] = ml_data
#             request.session['camera_data'] = camera_data

#             return JsonResponse({
#                 'success': True,
#                 'redirect': True,
#                 'redirect_url': '/results/',
#                 'message': "Data successfully processed and stored."
#             })

#         except Exception as e:
#             return JsonResponse({'success': False, 'message': f"Unexpected error: {str(e)}"})

#     return JsonResponse({'success': False, 'message': 'Invalid request method. Use POST.'}, status=400)


# import json
# from django.shortcuts import render

# def results(request):
#     """Renders the results.html template with ml_data and camera_data."""
#     try:
#         # 1. Retrieve data from the session
#         ml_data = request.session.get('ml_data')
#         camera_data = request.session.get('camera_data')

#         print("ML Data from Session:", ml_data)  # Debug print

#         # 2. Check if data exists
#         if ml_data is None or camera_data is None:
#             return render(request, 'error.html', {'message': 'Data not found in session.'})

#         # 3. If ml_data or camera_data are JSON strings, convert them to dictionaries
#         #    so the template can do dot-lookups.
#         if isinstance(ml_data, str):
#             try:
#                 ml_data = json.loads(ml_data)
#             except json.JSONDecodeError as e:
#                 return render(request, 'error.html', {
#                     'message': f"Invalid JSON data in session: {e}"
#                 })
#         if isinstance(camera_data, str):
#             try:
#                 camera_data = json.loads(camera_data)
#             except json.JSONDecodeError as e:
#                 return render(request, 'error.html', {
#                     'message': f"Invalid JSON data in session: {e}"
#                 })

#         # 4. Now ml_data and camera_data should be dictionaries.
#         #    Pass them to the template as dictionaries, not JSON strings.
#         return render(request, 'results.html', {
#             'ml_data': ml_data,
#             'camera_data': camera_data,
#         })

#     except Exception as e:
#         return render(request, 'error.html', {'message': f"An unexpected error occurred: {e}"})
# ##Yaha samma


#Original 
# import os
# import json
# import subprocess
# import re
# from django.conf import settings
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.shortcuts import render

# def submit_data(request):
#     return process_document(request, 'citizenship')

# @csrf_exempt
# def submit_idcard_data(request):
#     return process_document(request, 'idcard')

# def process_document(request, document_type):
#     if request.method == 'POST':
#         try:
#             # Decode the incoming JSON data from the request body
#             data = json.loads(request.body.decode('utf-8'))
#             print(f"Received data for {document_type}: {data}")

#             # Define directory paths (dynamic based on document_type)
#             # UPDATE THE INFERENCE PATH HERE
#             base_inference_dir = "/Users/arpanneupane75/Downloads/test - Copy/test/citizenship/document verification/inference"  # Updated inference path
#             input_dir = os.path.join(base_inference_dir, 'input')
#             os.makedirs(input_dir, exist_ok=True)

#             document_dir = os.path.join(input_dir, document_type)  # Create a specific directory for each doc type
#             os.makedirs(document_dir, exist_ok=True)

#             # File paths (dynamic based on document_type)
#             front_image_path = os.path.join(document_dir, 'front.jpg')  # Assuming front.jpg
#             back_image_path = os.path.join(document_dir, 'back.jpg')  # Assuming back.jpg even if one-sided
#             document_data_path = os.path.join(document_dir, f'{document_type}_data.json')

#             # Validation image path (remains in the general 'images' directory)
#             validation_dir = os.path.join(input_dir, 'images')
#             os.makedirs(validation_dir, exist_ok=True)
#             validation_image_path = os.path.join(validation_dir, 'validation_image.jpg')

#             # Save the JSON data to a file
#             with open(document_data_path, 'w', encoding='utf-8') as f:
#                 json.dump(data, f, indent=4, ensure_ascii=False)

#             # Construct the command for the backend_use.py script
#             script_path = os.path.join(base_inference_dir, 'backend_use.py')  # updated base inference dir

#             command = [
#                 'python3',
#                 script_path,
#                 '--front_image', front_image_path,
#                 '--back_image', back_image_path,
#                 '--validation_image', validation_image_path,
#                 '--document_data_json', document_data_path,
#                 '--language', data.get("language","np"),  # Default to 'en' if not specified
#                 '--document_type', document_type,  # Pass the document type to the script
#             ]

#             print(f"Executing command: {command}")

#             # Run the backend_use.py script
#             result = subprocess.run(command, capture_output=True, text=True)

#             if result.returncode != 0:
#                 error_message = f"Error running backend_use.py: {result.stderr}"
#                 print(error_message)
#                 return JsonResponse({'success': False, 'message': error_message})

#             # Parse the JSON output from backend_use.py
#             try:
#                 ml_data = json.loads(result.stdout)
#                 print(f"Parsed ml_data: {ml_data}")

#                 if "error" in ml_data:
#                     return JsonResponse({'success': False, 'message': ml_data["error"]})

#             except json.JSONDecodeError as e:
#                 print(f"Error decoding JSON from backend_use.py's output: {result.stdout}, {e}")
#                 return JsonResponse({'success': False, 'message': 'Error decoding JSON from backend_use.py output'})
          
#             # Load camera_data from file
#             camera_data_path = os.path.join(validation_dir, 'camera_data.json')
#             try:
#                 with open(camera_data_path, 'r') as f:
#                     camera_data = json.load(f)
#                 print(f"Parsed camera_data from {camera_data_path}: {camera_data}")
#             except FileNotFoundError:
#                 print(f"Camera data file not found: {camera_data_path}")
#                 return JsonResponse({'success': False, 'message': 'Camera data file not found'})
#             except json.JSONDecodeError:
#                 print(f"Error decoding JSON from camera data file: {camera_data_path}")
#                 return JsonResponse({'success': False, 'message': 'Error decoding JSON from camera data file'})

#             # Store data in the session
#             request.session['ml_data'] = ml_data
#             request.session['camera_data'] = camera_data

#             # Return success and redirect
#             return JsonResponse({
#                 'success': True,
#                 'redirect': True,
#                 'redirect_url': '/results/',
#                 'message': "Data successfully processed and stored."
#             })

#         except Exception as e:
#             error_message = f"An unexpected error occurred: {str(e)}"
#             print(error_message)
#             return JsonResponse({'success': False, 'message': error_message})
#     else:
#         return JsonResponse({'success': False, 'message': 'Invalid request method.  Use POST.'}, status=400)


# def results(request):
#     """Renders the results.html template with ml_data and camera_data."""
#     try:
#         # 1. Retrieve data from the session
#         ml_data = request.session.get('ml_data')
#         camera_data = request.session.get('camera_data')

#         print("ML Data:", ml_data)  # added to debug output
#         print("Camera Data:", camera_data)

#         # 2. Check if data exists
#         if ml_data is None or camera_data is None:
#             return render(request, 'results.html', {'ml_data': {}, 'camera_data': {}, 'error_message': 'Data not found in session.'}) # Render results with empty data and error message

#         # 3. Calculate Overall Validation Score
#         overall_score, overall_status = calculate_overall_validation(ml_data, camera_data)

#         # 4. Render the results.html template with the data and overall validation
#         return render(request, 'results.html', {
#             'ml_data': ml_data,
#             'camera_data': camera_data,
#             'overall_score': overall_score,
#             'overall_status': overall_status,
#         })

#     except Exception as e:
#         return render(request, 'results.html', {'ml_data': {}, 'camera_data': {}, 'overall_score': None, 'overall_status': None, 'error_message': f"An unexpected error occurred: {e}"})


# def calculate_overall_validation(ml_data, camera_data):
#     """Calculates the overall validation score based on the provided data and weights."""
#     # Initialize scores
#     camera_score = 0
#     classification_score = 0
#     ocr_score = 0
#     facial_recognition_score = 0

#     # Define weights
#     camera_weight = 0.20
#     classification_weight = 0.30
#     ocr_weight = 0.30
#     facial_recognition_weight = 0.20

#     # --- Camera Data Evaluation ---
#     #This needs to get a status
#     #A more advanced setup would have weights for different statuses
#     if (
#         camera_data
#         and camera_data.get("validation_results")
#         and camera_data["validation_results"].get("blur_check")
#         and camera_data["validation_results"].get("brightness_check")
#     ):
#         blur_check = camera_data["validation_results"]["blur_check"].get("status", False)
#         brightness_check = camera_data["validation_results"]["brightness_check"].get(
#             "status", False
#         )

#         camera_score = 100 if blur_check and brightness_check else 0  # 100 if both checks pass
#     else:
#         camera_score = 0
    
#     # --- Classification Data Evaluation ---
#     #This need to get a confidence and set it to 100
#     #Confidence needs to be over a certain amount to be true.
#     if (
#         ml_data
#         and ml_data.get("document_classification")
#         and ml_data["document_classification"].get("citizenship_front") is not None
#     ):
#          citizenship_front = ml_data["document_classification"]["citizenship_front"]
#          classification_score = 100 if citizenship_front > 0.3 else 0  # Example threshold of 0.3
#     else:
#         classification_score = 0

#     # --- OCR Data Evaluation ---
#     #Need to check to if there is data, otherwise its 100
#     if ml_data and ml_data.get("ocr_detection"):
#         ocr_data = ml_data["ocr_detection"]
#         ocr_score = 100 #default score is 100

#         #If it failed
#         if not ocr_data:
#             ocr_score = 0
#     else:
#         ocr_score = 0
    

#     # --- Facial Recognition Data Evaluation ---
#     #This needs to get a status
#     if (
#         ml_data
#         and ml_data.get("face_recognition")
#         and ml_data["face_recognition"].get("match_results") is not None
#     ):
#         facial_recognition_score = (
#             100 if ml_data["face_recognition"]["match_results"] else 0
#         )
#     else:
#         facial_recognition_score = 0


#     # Calculate weighted overall score
#     overall_score = (
#         camera_score * camera_weight
#         + classification_score * classification_weight
#         + ocr_score * ocr_weight
#         + facial_recognition_score * facial_recognition_weight
#     )

#     # Determine overall status
#     if overall_score >= 70:
#         overall_status = "Passed"
#     elif overall_score >= 50:
#         overall_status = "Review"
#     else:
#         overall_status = "Failed"

#     return round(overall_score, 2), overall_status  # Round to 2 decimal places


# import json
# import subprocess
# import re
# from django.conf import settings
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.shortcuts import render

# import os
# import json
# import subprocess
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt

# @csrf_exempt
# def process_document(request, document_type):
    
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body.decode('utf-8'))
#             print(f"Received data for {document_type}: {data}")

#             # Base directory
#             base_inference_dir = "/Users/arpanneupane75/Final/test/citizenship/document verification (1)/inference"
#             input_dir = os.path.join(base_inference_dir, 'input')
#             os.makedirs(input_dir, exist_ok=True)

#             # Main directory for the document type
#             document_dir = os.path.join(input_dir, 'citizenship') # Keep all data under citizenship
#             os.makedirs(document_dir, exist_ok=True)

#             # Subdirectory for images
#             images_dir = os.path.join(input_dir, 'images') # Put images inside citizenship/images
#             os.makedirs(images_dir, exist_ok=True)

#             # File paths
#             front_image_path = os.path.join(document_dir, 'front.jpg')
#             back_image_path = os.path.join(document_dir, 'back.jpg')
#             validation_image_path = os.path.join(images_dir, 'validation_image.jpg')
#             document_data_path = os.path.join(images_dir, f'{document_type}_data.json') # Store JSON with doc type

#             # Save JSON data
#             with open(document_data_path, 'w', encoding='utf-8') as f:
#                 json.dump(data, f, indent=4, ensure_ascii=False)

#             # Construct the command for backend_use.py
#             script_path = os.path.join(base_inference_dir, 'backend_use.py')

           

#             command = [
#                 'python3',
#                 script_path,
#                 '--front_image', front_image_path,
#                 '--back_image', back_image_path,
#                 '--validation_image', validation_image_path,
#                 '--document_data_json', document_data_path,
#                 '--language', data.get("language", "np"),
#                 '--document_type', document_type,
#                 '--output_dir', document_dir # Pass output directory to backend script
                
#             ]
#             print(f"Executing command: {command}")
#             result = subprocess.run(command, capture_output=True, text=True)
#             ml_data_path = os.path.join(document_dir, 'ml_data.json')
#             try:
#                 with open(ml_data_path, 'r') as f:
#                     ml_data = json.load(f)
#                 if "error" in ml_data:
#                     return JsonResponse({'success': False, 'message': ml_data["error"]})

#             except FileNotFoundError:
#                 return JsonResponse({'success': False, 'message': f'ML data file not found at {ml_data_path}'})
#             except json.JSONDecodeError:
#                 return JsonResponse({'success': False, 'message': 'Error decoding JSON from ml_data.json'})
            
#             # Load camera_data from file
#             camera_data_path = os.path.join(images_dir, 'camera_data.json')
#             try:
#                 with open(camera_data_path, 'r') as f:
#                     camera_data = json.load(f)
#             except FileNotFoundError:
#                 return JsonResponse({'success': False, 'message': 'Camera data file not found'})

#             # Store data in session
#             request.session['ml_data'] = ml_data
#             request.session['camera_data'] = camera_data

#             return JsonResponse({
#                 'success': True,
#                 'redirect': True,
#                 'redirect_url': '/results/',
#                 'message': "Data successfully processed and stored."
#             })

#         except Exception as e:
#             return JsonResponse({'success': False, 'message': f"Unexpected error: {str(e)}"})

#     return JsonResponse({'success': False, 'message': 'Invalid request method. Use POST.'}, status=400)

# def submit_data(request):
#     return process_document(request, 'citizenship')

# def submit_idcard_data(request):
#     return process_document(request, 'idcard')

# import json
# from django.shortcuts import render

# def results(request):
#     """Renders the results.html template with ml_data and camera_data."""
#     try:
#         # 1. Retrieve data from the session
#         ml_data = request.session.get('ml_data')
#         camera_data = request.session.get('camera_data')

#         print("ML Data from Session:", ml_data)  # Debug print

#         # 2. Check if data exists
#         if ml_data is None or camera_data is None:
#             return render(request, 'error.html', {'message': 'Data not found in session.'})

#         # 3. If ml_data or camera_data are JSON strings, convert them to dictionaries
#         #    so the template can do dot-lookups.
#         if isinstance(ml_data, str):
#             try:
#                 ml_data = json.loads(ml_data)
#             except json.JSONDecodeError as e:
#                 return render(request, 'error.html', {
#                     'message': f"Invalid JSON data in session: {e}"
#                 })
#         if isinstance(camera_data, str):
#             try:
#                 camera_data = json.loads(camera_data)
#             except json.JSONDecodeError as e:
#                 return render(request, 'error.html', {
#                     'message': f"Invalid JSON data in session: {e}"
#                 })

#         # 4. Now ml_data and camera_data should be dictionaries.
#         #    Pass them to the template as dictionaries, not JSON strings.
#         return render(request, 'results.html', {
#             'ml_data': ml_data,
#             'camera_data': camera_data,
#         })

#     except Exception as e:
#         return render(request, 'error.html', {'message': f"An unexpected error occurred: {e}"})



# import json
# import subprocess
# import re
# from django.conf import settings
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.shortcuts import render

# import os
# import json
# import subprocess
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt


# @csrf_exempt
# def process_document(request, document_type):
    
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body.decode('utf-8'))
#             print(f"Received data for {document_type}: {data}")

#             # Base directory
#             base_inference_dir = "/Users/arpanneupane75/Final/test/citizenship/document verification (1)/inference"
#             input_dir = os.path.join(base_inference_dir, 'input')
#             os.makedirs(input_dir, exist_ok=True)

#             # Main directory for the document type
#             document_dir = os.path.join(input_dir, 'citizenship') # Keep all data under citizenship
#             os.makedirs(document_dir, exist_ok=True)

#             # Subdirectory for images
#             images_dir = os.path.join(input_dir, 'images') # Put images inside citizenship/images
#             os.makedirs(images_dir, exist_ok=True)

#             # File paths
#             front_image_path = os.path.join(document_dir, 'front.jpg')
#             back_image_path = os.path.join(document_dir, 'back.jpg')
#             validation_image_path = os.path.join(images_dir, 'validation_image.jpg')
#             document_data_path = os.path.join(images_dir, f'{document_type}_data.json') # Store JSON with doc type

#             # Save JSON data
#             with open(document_data_path, 'w', encoding='utf-8') as f:
#                 json.dump(data, f, indent=4, ensure_ascii=False)

#             # Construct the command for backend_use.py
#             script_path = os.path.join(base_inference_dir, 'backend_use.py')

#             # Set default language based on document type
#             default_language = "np" if document_type == "citizenship" else "en"
#             language = data.get("language", default_language)

#             command = [
#                 'python3',
#                 script_path,
#                 '--front_image', front_image_path,
#                 '--back_image', back_image_path,
#                 '--validation_image', validation_image_path,
#                 '--document_data_json', document_data_path,
#                 '--language', language,
#                 '--document_type', document_type,
#                 '--output_dir', document_dir # Pass output directory to backend script
                
#             ]
#             print(f"Executing command: {command}")
#             result = subprocess.run(command, capture_output=True, text=True)
#             ml_data_path = os.path.join(document_dir, 'ml_data.json')
#             try:
#                 with open(ml_data_path, 'r') as f:
#                     ml_data = json.load(f)
#                 if "error" in ml_data:
#                     return JsonResponse({'success': False, 'message': ml_data["error"]})

#             except FileNotFoundError:
#                 return JsonResponse({'success': False, 'message': f'ML data file not found at {ml_data_path}'})
#             except json.JSONDecodeError:
#                 return JsonResponse({'success': False, 'message': 'Error decoding JSON from ml_data.json'})
            
#             # Load camera_data from file
#             camera_data_path = os.path.join(images_dir, 'camera_data.json')
#             try:
#                 with open(camera_data_path, 'r') as f:
#                     camera_data = json.load(f)
#             except FileNotFoundError:
#                 return JsonResponse({'success': False, 'message': 'Camera data file not found'})

#             # Store data in session
#             request.session['ml_data'] = ml_data
#             request.session['camera_data'] = camera_data

#             return JsonResponse({
#                 'success': True,
#                 'redirect': True,
#                 'redirect_url': '/results/',
#                 'message': "Data successfully processed and stored."
#             })

#         except Exception as e:
#             return JsonResponse({'success': False, 'message': f"Unexpected error: {str(e)}"})

#     return JsonResponse({'success': False, 'message': 'Invalid request method. Use POST.'}, status=400)

# def submit_data(request):
#     return process_document(request, 'citizenship')

# def submit_idcard_data(request):
#     return process_document(request, 'idcard')

# def submit_data(request):
#     return process_document(request, 'citizenship')

# def submit_idcard_data(request):
#     return process_document(request, 'idcard')

# import json
# from django.shortcuts import render

# def results(request):
#     """Renders the results.html template with ml_data and camera_data."""
#     try:
#         # 1. Retrieve data from the session
#         ml_data = request.session.get('ml_data')
#         camera_data = request.session.get('camera_data')

#         print("ML Data from Session:", ml_data)  # Debug print

#         # 2. Check if data exists
#         if ml_data is None or camera_data is None:
#             return render(request, 'error.html', {'message': 'Data not found in session.'})

#         # 3. If ml_data or camera_data are JSON strings, convert them to dictionaries
#         #    so the template can do dot-lookups.
#         if isinstance(ml_data, str):
#             try:
#                 ml_data = json.loads(ml_data)
#             except json.JSONDecodeError as e:
#                 return render(request, 'error.html', {
#                     'message': f"Invalid JSON data in session: {e}"
#                 })
#         if isinstance(camera_data, str):
#             try:
#                 camera_data = json.loads(camera_data)
#             except json.JSONDecodeError as e:
#                 return render(request, 'error.html', {
#                     'message': f"Invalid JSON data in session: {e}"
#                 })

#         # 4. Now ml_data and camera_data should be dictionaries.
#         #    Pass them to the template as dictionaries, not JSON strings.
#         return render(request, 'results.html', {
#             'ml_data': ml_data,
#             'camera_data': camera_data,
#         })

#     except Exception as e:
#         return render(request, 'error.html', {'message': f"An unexpected error occurred: {e}"})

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
# front_model_path = r"/Users/arpanneupane75/Final/test/citizenship/finger/front_best.pt"
# back_model_path = r"/Users/arpanneupane75/Final/test/citizenship/finger/back_best.pt"

# front_model = YOLO(front_model_path)
# back_model = YOLO(back_model_path)

# # Function to process images with YOLO model
# def detect_objects(image, model, is_back=False):
#     results = model(image)
#     detections = {}

#     # Define object names based on the model type
#     object_names = ["thumb print"] if is_back else ["Printed_logo", "Silver_patch", "Stamped_logo"]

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


# @csrf_exempt
# def process_document(request, document_type):
    
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body.decode('utf-8'))
#             print(f"Received data for {document_type}: {data}")

#             # Base directory
#             base_inference_dir = "/Users/arpanneupane75/Final/test/citizenship/document_verification/inference"
#             input_dir = os.path.join(base_inference_dir, 'input')
#             os.makedirs(input_dir, exist_ok=True)

#             # Main directory for the document type
#             document_dir = os.path.join(input_dir, 'citizenship') # Keep all data under citizenship
#             os.makedirs(document_dir, exist_ok=True)

#             # Subdirectory for images
#             images_dir = os.path.join(input_dir, 'images') # Put images inside citizenship/images
#             os.makedirs(images_dir, exist_ok=True)

#             # File paths
#             front_image_path = os.path.join(document_dir, 'front.jpg')
#             back_image_path = os.path.join(document_dir, 'back.jpg')
#             validation_image_path = os.path.join(images_dir, 'validation_image.jpg')
#             document_data_path = os.path.join(images_dir, f'{document_type}_data.json') # Store JSON with doc type

#             # Save JSON data
#             with open(document_data_path, 'w', encoding='utf-8') as f:
#                 json.dump(data, f, indent=4, ensure_ascii=False)

#             # Construct the command for backend_use.py
#             script_path = os.path.join(base_inference_dir, 'backend_use.py')

#             # Set default language based on document type
#             default_language = "np" if document_type == "citizenship" else "en"
#             language = data.get("language", default_language)

#             command = [
#                 'python3',
#                 script_path,
#                 '--front_image', front_image_path,
#                 '--back_image', back_image_path,
#                 '--validation_image', validation_image_path,
#                 '--document_data_json', document_data_path,
#                 '--language', language,
#                 '--document_type', document_type,
#                 '--output_dir', document_dir # Pass output directory to backend script
                
#             ]
#             print(f"Executing command: {command}")
#             result = subprocess.run(command, capture_output=True, text=True)
#             ml_data_path = os.path.join(document_dir, 'ml_data.json')
#             try:
#                 with open(ml_data_path, 'r') as f:
#                     ml_data = json.load(f)
#                 if "error" in ml_data:
#                     return JsonResponse({'success': False, 'message': ml_data["error"]})

#             except FileNotFoundError:
#                 return JsonResponse({'success': False, 'message': f'ML data file not found at {ml_data_path}'})
#             except json.JSONDecodeError:
#                 return JsonResponse({'success': False, 'message': 'Error decoding JSON from ml_data.json'})

#             # Run fingerprint detection if the document is citizenship
#             fingerprint_data = {}
#             if document_type == "citizenship":
#                 fingerprint_front_image_path = os.path.join(document_dir, 'front.jpg')
#                 fingerprint_back_image_path = os.path.join(document_dir, 'back.jpg')  # Corrected path
#                 front_results, back_results = process_fingerprint(fingerprint_front_image_path, fingerprint_back_image_path)

#                 if front_results is not None and back_results is not None:
#                     fingerprint_data = {
#                         "front_image_detection": front_results,
#                         "back_image_detection": back_results
#                     }
#                     fingerprint_output_path = os.path.join(document_dir, "finger_print.json")
#                     with open(fingerprint_output_path, 'w') as f:
#                         json.dump(fingerprint_data, f, indent=3)
#                     print(f"Fingerprint data saved to {fingerprint_output_path}")
#                     # Add fingerprint data to ml_data
#                     ml_data['fingerprint_data'] = fingerprint_data
#                 else:
#                     print("Fingerprint detection failed.  Continuing without fingerprint data.")

            
#             # Load camera_data from file
#             camera_data_path = os.path.join(images_dir, 'camera_data.json')
#             try:
#                 with open(camera_data_path, 'r') as f:
#                     camera_data = json.load(f)
#             except FileNotFoundError:
#                 return JsonResponse({'success': False, 'message': 'Camera data file not found'})

#             # Store data in session
#             request.session['ml_data'] = ml_data
#             request.session['camera_data'] = camera_data

#             return JsonResponse({
#                 'success': True,
#                 'redirect': True,
#                 'redirect_url': '/results/',
#                 'message': "Data successfully processed and stored."
#             })

#         except Exception as e:
#             return JsonResponse({'success': False, 'message': f"Unexpected error: {str(e)}"})

#     return JsonResponse({'success': False, 'message': 'Invalid request method. Use POST.'}, status=400)

# def submit_data(request):
#     return process_document(request, 'citizenship')

# def submit_idcard_data(request):
#     return process_document(request, 'idcard')

# def results(request):
#     """Renders the results.html template with ml_data and camera_data."""
#     try:
#         # 1. Retrieve data from the session
#         ml_data = request.session.get('ml_data')
#         camera_data = request.session.get('camera_data')

#         print("ML Data from Session:", ml_data)  # Debug print

#         # 2. Check if data exists
#         if ml_data is None or camera_data is None:
#             return render(request, 'error.html', {'message': 'Data not found in session.'})

#         # 3. If ml_data or camera_data are JSON strings, convert them to dictionaries
#         #    so the template can do dot-lookups.
#         if isinstance(ml_data, str):
#             try:
#                 ml_data = json.loads(ml_data)
#             except json.JSONDecodeError as e:
#                 return render(request, 'error.html', {
#                     'message': f"Invalid JSON data in session: {e}"
#                 })
#         if isinstance(camera_data, str):
#             try:
#                 camera_data = json.loads(camera_data)
#             except json.JSONDecodeError as e:
#                 return render(request, 'error.html', {
#                     'message': f"Invalid JSON data in session: {e}"
#                 })

#         # 4. Now ml_data and camera_data should be dictionaries.
#         #    Pass them to the template as dictionaries, not JSON strings.
#         return render(request, 'results.html', {
#             'ml_data': ml_data,
#             'camera_data': camera_data,
#         })

#     except Exception as e:
#         return render(request, 'error.html', {'message': f"An unexpected error occurred: {e}"})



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
    object_names = ["thumb print"] if is_back else ["Printed_logo", "Silver_patch", "Stamped_logo"]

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

@csrf_exempt
def process_document(request, document_type):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method. Use POST.'}, status=400)

    try:
        data = json.loads(request.body.decode('utf-8'))
        print(f"Received data for {document_type}: {data}")

        # Define paths
        base_inference_dir = "/Users/arpanneupane75/Final/test/citizenship/document_verification/inference"
        input_dir = os.path.join(base_inference_dir, 'input')
        document_dir = os.path.join(input_dir, 'citizenship')
        images_dir = os.path.join(input_dir, 'images')

        os.makedirs(document_dir, exist_ok=True)
        os.makedirs(images_dir, exist_ok=True)

        # File paths
        front_image_path = os.path.join(document_dir, 'front.jpg')
        back_image_path = os.path.join(document_dir, 'back.jpg')
        validation_image_path = os.path.join(images_dir, 'validation_image.jpg')
        document_data_path = os.path.join(images_dir, f'{document_type}_data.json')

        # Save the JSON input
        with open(document_data_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        # Run backend_use.py
        script_path = os.path.join(base_inference_dir, 'backend_use.py')
        default_language = "np" if document_type == "citizenship" else "en"
        language = data.get("language", default_language)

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

        # Check for subprocess errors
        if result.returncode != 0:
            print("Subprocess stderr:", result.stderr)
            return JsonResponse({
                'success': False,
                'message': 'Document processing script failed.',
                'stderr': result.stderr
            })

        ml_data_path = os.path.join(document_dir, 'ml_data.json')
        try:
            with open(ml_data_path, 'r') as f:
                ml_data = json.load(f)
        except FileNotFoundError:
            return JsonResponse({'success': False, 'message': f'ML data file not found at {ml_data_path}'})
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'message': 'Error decoding JSON from ml_data.json'})

        if "error" in ml_data:
            return JsonResponse({'success': False, 'message': ml_data["error"]})

        # Fingerprint detection
        fingerprint_data = {}
        if document_type == "citizenship":
            front_results, back_results = process_fingerprint(front_image_path, back_image_path)

            if front_results is not None and back_results is not None:
                fingerprint_data = {
                    "front_image_detection": front_results,
                    "back_image_detection": back_results
                }
                fingerprint_output_path = os.path.join(document_dir, "finger_print.json")
                with open(fingerprint_output_path, 'w') as f:
                    json.dump(fingerprint_data, f, indent=3)
                print(f"Fingerprint data saved to {fingerprint_output_path}")
                ml_data['fingerprint_data'] = fingerprint_data
            else:
                print("Warning: Fingerprint detection failed (images could not be read).")

        # Load camera data
        camera_data_path = os.path.join(images_dir, 'camera_data.json')
        try:
            with open(camera_data_path, 'r') as f:
                camera_data = json.load(f)
        except FileNotFoundError:
            return JsonResponse({'success': False, 'message': 'Camera data file not found'})
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'message': 'Error decoding camera_data.json'})

        # Store in session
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
    except Exception as e:
        import traceback
        print("Unexpected exception:", traceback.format_exc())
        return JsonResponse({'success': False, 'message': f"Unexpected error: {str(e)}"})



def submit_data(request):
    return process_document(request, 'citizenship')

def submit_idcard_data(request):
    return process_document(request, 'idcard')

def results(request):
    """Renders the results.html template with ml_data and camera_data."""
    try:
        # 1. Retrieve data from the session
        ml_data = request.session.get('ml_data')
        camera_data = request.session.get('camera_data')

        print("ML Data from Session:", ml_data)  # Debug print

        # 2. Check if data exists
        if ml_data is None or camera_data is None:
            return render(request, 'error.html', {'message': 'Data not found in session.'})

        # 3. If ml_data or camera_data are JSON strings, convert them to dictionaries
        #    so the template can do dot-lookups.
        if isinstance(ml_data, str):
            try:
                ml_data = json.loads(ml_data)
            except json.JSONDecodeError as e:
                return render(request, 'error.html', {
                    'message': f"Invalid JSON data in session: {e}"
                })
        if isinstance(camera_data, str):
            try:
                camera_data = json.loads(camera_data)
            except json.JSONDecodeError as e:
                return render(request, 'error.html', {
                    'message': f"Invalid JSON data in session: {e}"
                })

        # 4. Now ml_data and camera_data should be dictionaries.
        #    Pass them to the template as dictionaries, not JSON strings.
        return render(request, 'results.html', {
            'ml_data': ml_data,
            'camera_data': camera_data,
        })

    except Exception as e:
        return render(request, 'error.html', {'message': f"An unexpected error occurred: {e}"})