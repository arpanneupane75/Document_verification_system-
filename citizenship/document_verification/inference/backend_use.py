# import os
# from transformers.utils.logging import set_verbosity_error

# os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
# set_verbosity_error()

# from trocr_english import ocr_document as ocr_document_en
# from trocr_nepali import ocr_document as ocr_document_np
# from document_classification import document_predict
# from face_recog import face_rec
# from fuzzy_logic import find_similarity_location, load_json_file, extract_result


# print()
# #################################################################################################################
# # Usage of document classification

# # inputs
# image_path = 'input/images/aachal.jpg'

# document_type = document_predict(image_path)
# for key, value in document_type.items():
#     print(f"{key}: {value}")

# print()
# #################################################################################################################
# # Usage of face recognition

# # inputs
# citizenship_face = "input/images/aachal.jpg"
# pp_face = "input/images/aachal_pp.png"

# results = face_rec(citizenship_face, pp_face)
# for key, value in results.items():
#     print(f"{key}: {value}")

# print()
# #################################################################################################################
# # Usage of OCR detection

# # inputs
# image_path = 'input/images/aachal.jpg'
# data_json = load_json_file('input/forms/citizenship.json')
# language = "np"

# text_output = None
# if language == "en":
#     text_output = ocr_document_en(image_path)
# elif language == "np":
#     text_output = ocr_document_np(image_path)

# results = extract_result(data_json, text_output)
# for key, value in results.items():
#     print(f"{key}: {value}")

##original##

# import os
# import json
# import numpy as np
# import argparse
# import traceback  # Import the traceback module
# from transformers.utils.logging import set_verbosity_error

# os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Suppress TensorFlow warnings
# set_verbosity_error()  # Suppress Hugging Face Transformers warnings

# from trocr_english import ocr_document as ocr_document_en
# from trocr_nepali import ocr_document as ocr_document_np
# from document_classification import document_predict  # You may not need this here, check your actual usage
# from face_recog import face_rec
# from fuzzy_logic import find_similarity_location, load_json_file, extract_result


# import os
# import json
# import argparse
# import traceback  # Import the traceback module
# from transformers.utils.logging import set_verbosity_error

# os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Suppress TensorFlow warnings
# set_verbosity_error()  # Suppress Hugging Face Transformers warnings

# from trocr_english import ocr_document as ocr_document_en
# from trocr_nepali import ocr_document as ocr_document_np
# from document_classification import document_predict  # You may not need this here, check your actual usage
# from face_recog import face_rec
# from fuzzy_logic import find_similarity_location, load_json_file, extract_result


# def process_document(front_image, back_image, validation_image, document_data_json, language, document_type):
#     """
#     Processes the document, performing OCR, face recognition, and fuzzy matching.

#     Args:
#         front_image (str): Path to the front image of the document.
#         back_image (str): Path to the back image of the document.
#         validation_image (str): Path to the validation image (e.g., from a camera).
#         document_data_json (str): Path to the JSON file containing document field definitions.
#         language (str): Language of the document ("en" or "np").
#         document_type (str): Type of document being processed.

#     Returns:
#         dict: A dictionary containing the results of the processing, or an error message.
#     """
#     # Initialize results dictionary
#     results = {"success": True}  # Start with success assuming all goes well

#     try:
#         # 1. Document Classification (Optional - use if you need to re-verify document type)
#         try:
#             print("Calling document_predict...") #Debug statement
#             document_type_prediction = document_predict(front_image)  # Consider only using this in the view or initial data ingest
#             print(f"Document Prediction Result: {document_type_prediction}") #Also Debug Statement
#             # Check and convert float values
#             if isinstance(document_type_prediction, dict):
#                 for key, value in document_type_prediction.items():
#                     if isinstance(value, (float, np.float32, np.float64)):
#                         document_type_prediction[key] = str(value)  # Convert to string
#             results["document_type"] = document_type_prediction
#         except Exception as e:
#             print(f"Error in document classification: {traceback.format_exc()}")
#             results["document_type"] = None # Set this to None so the code doesn't break later

#         # 2. Face Recognition
#         try:
#             face_results = face_rec(front_image, validation_image)  #Use front image rather than citizenship_face
#             results["face_recognition"] = face_results # Store face results
#             #if not face_results.get('success', False):  #Check if 'success' key exists and is True.
#             #    return {"success": False, "message": f"Face recognition failed: {face_results.get('message', 'Unknown error')}"}
#             if not face_results.get("success", True): # Check if success is not True.
#                 results["success"] = False #Set success as false

#         except Exception as e:
#             print(f"Error in face_rec: {traceback.format_exc()}") #Debug
#             results["face_recognition"] = {"success": False, "message": f"Face recognition error: {str(e)}"}
#             results["success"] = False # Set success as false

#         # 3. OCR and Fuzzy Matching
#         try:
#             data_json = load_json_file(document_data_json)
#             if language == "en":
#                 text_output = ocr_document_en(front_image)  #Process ONLY front image with OCR
#             elif language == "np":
#                 text_output = ocr_document_np(front_image) #Process ONLY front image with OCR
#             else:
#                 results["success"] = False
#                 results["ocr_extraction"] = {"success": False, "message": f"Unsupported language: {language}"} # make the code not throw exception.
#                 #return {"success": False, "message": f"Unsupported language: {language}"}

#             ocr_results = extract_result(data_json, text_output) #Fixed typo in variable name.
#             if not ocr_results:
#               results["success"] = False
#               results["ocr_extraction"] = {"success": False, "message": "OCR extraction failed or returned empty results."} #This part is changed to not throw exception.

#             results["ocr_extraction"] = ocr_results
#         except Exception as e:
#             print(f"Error in OCR/Fuzzy Matching: {traceback.format_exc()}") #Debug
#             results["ocr_extraction"] = {"success": False, "message": f"OCR/Fuzzy matching error: {str(e)}"}
#             results["success"] = False

#         print(f"Final Results before JSON: {results}") #Debug

#         return results  # Return the COMBINED results dictionary

#     except Exception as e:
#         print(f"An unexpected error occurred: {traceback.format_exc()}")
#         return {"success": False, "message": f"An unexpected error occurred: {str(e)}"}


# if __name__ == "__main__":
#     parser = argparse.ArgumentParser(description="Process document images and data.")
#     parser.add_argument("--front_image", required=True, help="Path to the front image of the document.")
#     parser.add_argument("--back_image", required=True, help="Path to the back image of the document.")  # You may not need this
#     parser.add_argument("--validation_image", required=True, help="Path to the validation image.")
#     parser.add_argument("--document_data_json", required=True, help="Path to the JSON file containing document field definitions.")
#     parser.add_argument("--language", required=True, help="Path to the JSON file containing document field definitions.")
#     parser.add_argument("--document_type", required=True, help="Type of the document")

#     args = parser.parse_args()

#     results = process_document(
#         args.front_image,
#         args.back_image,
#         args.validation_image,
#         args.document_data_json,
#         args.language,
#         args.document_type
#     )

#     print(json.dumps(results, indent=4, ensure_ascii=False))

import os
import json
import numpy as np
import argparse
import traceback
from transformers.utils.logging import set_verbosity_error

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
set_verbosity_error()

from trocr_english import ocr_document as ocr_document_en
from trocr_nepali import ocr_document as ocr_document_np
from document_classification import document_predict
from face_recog import face_rec
from fuzzy_logic import find_similarity_location, load_json_file, extract_result


def process_document(front_image, back_image, validation_image, document_data_json, language, document_type):
    results = {"success": True}

    try:
        try:
            document_type_prediction = document_predict(front_image)
            if isinstance(document_type_prediction, dict):
                for key, value in document_type_prediction.items():
                    if isinstance(value, (float, np.float32, np.float64)):
                        document_type_prediction[key] = str(value)
            results["document_type"] = document_type_prediction
        except:
            results["document_type"] = None

        try:
            face_results = face_rec(front_image, validation_image)
            results["face_recognition"] = face_results
            if not face_results.get("success", True):
                results["success"] = False

        except:
            results["face_recognition"] = {"success": False}
            results["success"] = False

        try:
            data_json = load_json_file(document_data_json)
            if language == "en":
                text_output = ocr_document_en(front_image)
            elif language == "np":
                text_output = ocr_document_np(front_image)
            else:
                results["success"] = False
                results["ocr_extraction"] = {"success": False}

            ocr_results = extract_result(data_json, text_output)
            if not ocr_results:
                results["success"] = False
                results["ocr_extraction"] = {"success": False}

            results["ocr_extraction"] = ocr_results
        except:
            results["ocr_extraction"] = {"success": False}
            results["success"] = False

        return results

    except:
        return {"success": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process document images and data.")
    parser.add_argument("--front_image", required=True, help="Path to the front image of the document.")
    parser.add_argument("--back_image", required=True, help="Path to the back image of the document.")
    parser.add_argument("--validation_image", required=True, help="Path to the validation image.")
    parser.add_argument("--document_data_json", required=True, help="Path to the JSON file containing document field definitions.")
    parser.add_argument("--language", required=True, help="Path to the JSON file containing document field definitions.")
    parser.add_argument("--document_type", required=True, help="Type of the document")
    parser.add_argument("--output_dir", required=True, help="Path to the output directory where ml_data.json will be saved.")


    args = parser.parse_args()

    results = process_document(
        args.front_image,
        args.back_image,
        args.validation_image,
        args.document_data_json,
        args.language,
        args.document_type
    )

    output_file_path = os.path.join(args.output_dir, "ml_data.json")
    print("output file path",output_file_path);

    os.makedirs(args.output_dir, exist_ok=True) #Ensure directory exists

    with open(output_file_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)