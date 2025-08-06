
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import json
import numpy as np
import argparse
import traceback

# Set Transformers verbosity to error
from transformers.utils.logging import set_verbosity_error
set_verbosity_error()

# Import internal OCR and processing modules
from trocr_english import ocr_document as ocr_document_en
from trocr_nepali import ocr_document as ocr_document_np
from document_classification import document_predict
from face_recog import face_rec
from fuzzy_logic import find_similarity_location, load_json_file, extract_result


def process_document(front_image, back_image, validation_image, document_data_json, language, document_type):
    """
    Main function to process the document and return results as a dictionary.
    """
    results = {"success": True}

    # 1. Document Type Prediction
    try:
        document_type_prediction = document_predict(front_image)
        if isinstance(document_type_prediction, dict):
            # Convert all float values to string for serialization
            for key, value in document_type_prediction.items():
                if isinstance(value, (float, np.float32, np.float64)):
                    document_type_prediction[key] = str(value)
        results["document_type"] = document_type_prediction
    except Exception:
        traceback.print_exc()
        results["document_type"] = None

    # 2. Face Recognition between front image and validation image
    try:
        face_results = face_rec(front_image, validation_image)
        results["face_recognition"] = face_results
        if not face_results.get("success", True):
            results["success"] = False
    except Exception:
        traceback.print_exc()
        results["face_recognition"] = {"success": False}
        results["success"] = False

    # 3. OCR Extraction
    try:
        data_json = load_json_file(document_data_json)

        # Choose OCR model based on language
        if language == "en":
            text_output = ocr_document_en(front_image)
        elif language == "np":
            text_output = ocr_document_np(front_image)
        else:
            raise ValueError("Invalid language. Use 'en' or 'np'.")

        # Extract fields based on expected format
        ocr_results = extract_result(data_json, text_output)
        if not ocr_results:
            results["success"] = False
            results["ocr_extraction"] = {"success": False}
        else:
            results["ocr_extraction"] = ocr_results
    except Exception:
        traceback.print_exc()
        results["ocr_extraction"] = {"success": False}
        results["success"] = False

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process document images and extract data using OCR and ML models.")

    parser.add_argument("--front_image", required=True, help="Path to the front image of the document.")
    parser.add_argument("--back_image", required=True, help="Path to the back image of the document.")
    parser.add_argument("--validation_image", required=True, help="Path to the real-time captured face image for validation.")
    parser.add_argument("--document_data_json", required=True, help="Path to the JSON file defining expected document fields.")
    parser.add_argument("--language", required=True, choices=["en", "np"], help="Language of the document: 'en' for English, 'np' for Nepali.")
    parser.add_argument("--document_type", required=True, help="Type of the document (e.g., license, citizenship).")
    parser.add_argument("--output_dir", required=True, help="Directory to save the output JSON file.")

    args = parser.parse_args()

    # Run document processing
    results = process_document(
        args.front_image,
        args.back_image,
        args.validation_image,
        args.document_data_json,
        args.language,
        args.document_type
    )

    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)
    output_file_path = os.path.join(args.output_dir, "ml_data.json")

    # Save results to output JSON file
    with open(output_file_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    print(f"[✅] Output saved to: {output_file_path}")
