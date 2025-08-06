# import cv2
# import face_recognition
# import numpy as np


# def linear_to_quadratic(x):
#     return ((-(x/100-1)**2) + 1)*100


# def face_rec(img_path1, img_path2):
    
#     def get_face_encoding_and_location(img_path):
#         try:
#             img = cv2.imread(img_path)
#             rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#             face_locations = face_recognition.face_locations(rgb_img)
#             face_encodings = face_recognition.face_encodings(rgb_img, face_locations)
            
#             if len(face_locations) == 0:
#                 raise ValueError("No faces detected in the image.")
#             elif len(face_locations) > 1:
#                 return face_encodings[0], face_locations[0]
#             else:
#                 return face_encodings[0], face_locations[0]
            
#         except Exception as e:
#             raise RuntimeError(f"Error processing image '{img_path}': {str(e)}")
    
#     img_encoding1, face_locations1 = get_face_encoding_and_location(img_path1)
#     img_encoding2, face_locations2 = get_face_encoding_and_location(img_path2)
    
#     # Calculate the face distance and convert to percentage similarity
#     face_distances = face_recognition.face_distance([img_encoding1], img_encoding2)
#     similarity_score = 1 - face_distances[0]  # Similarity is 1 minus the distance
#     similarity_percentage = similarity_score * 100  # Convert to percentage
    
#     # Compare faces using face_recognition
#     match_results = face_recognition.compare_faces([img_encoding1], img_encoding2)
    
#     results = {
#         'similarity_percentage': linear_to_quadratic(similarity_percentage),
#         'face_distance': face_distances[0],
#         'face_locations': [face_locations1, face_locations2],
#         'match_results': match_results,
#         'all_face_locations_img1': face_recognition.face_locations(cv2.cvtColor(cv2.imread(img_path1), cv2.COLOR_BGR2RGB)),
#         'all_face_locations_img2': face_recognition.face_locations(cv2.cvtColor(cv2.imread(img_path2), cv2.COLOR_BGR2RGB))
#     }
    
#     return results


# # usage
# # citizenship_face = "input/images/aachal.jpg"
# # pp_face = "input/images/aachal_pp.png"
# # result = face_rec(citizenship_face, pp_face)
# # for key, value in result.items():
# #     print(f"{key}: {value}")
import cv2
import face_recognition
import numpy as np
import traceback  # Import traceback for detailed error messages

def linear_to_quadratic(x):
    return ((-(x/100-1)**2) + 1)*100

def face_rec(img_path1, img_path2):
    """
    Compares two faces using face recognition.

    Args:
        img_path1 (str): Path to the first image.
        img_path2 (str): Path to the second image.

    Returns:
        dict: A dictionary containing the results of the face comparison,
              or an error message if an error occurred.
    """

    def get_face_encoding_and_location(img_path):
        """
        Helper function to get the face encoding and location from an image.
        """
        try:
            print(f"Attempting to load image: {img_path}")
            img = cv2.imread(img_path)
            if img is None:
                raise ValueError(f"Could not load image: {img_path}.  Check file path and image format.")

            rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_img)

            if len(face_locations) == 0:
                raise ValueError(f"No faces detected in the image: {img_path}")

            face_encodings = face_recognition.face_encodings(rgb_img, face_locations)

            if not face_encodings:  # Check if face_encodings is empty
                raise ValueError(f"No face encodings found in image: {img_path}")

            return face_encodings[0], face_locations[0]

        except Exception as e:
            print(f"Error in get_face_encoding_and_location for {img_path}: {traceback.format_exc()}") #Debug
            raise  # Re-raise the exception to be caught in the outer try block

    try:
        img_encoding1, face_locations1 = get_face_encoding_and_location(img_path1)
        img_encoding2, face_locations2 = get_face_encoding_and_location(img_path2)

        # Calculate the face distance and convert to percentage similarity
        face_distances = face_recognition.face_distance([img_encoding1], img_encoding2)
        similarity_score = 1 - face_distances[0]  # Similarity is 1 minus the distance
        similarity_percentage = similarity_score * 100  # Convert to percentage

        # Compare faces using face_recognition
        match_results = face_recognition.compare_faces([img_encoding1], img_encoding2)

        # Convert numpy.bool_ to Python bool
        match_results = [bool(result) for result in match_results]  #This is the fix

        results = {
            "success": True,  # Add success flag
            'similarity_percentage': linear_to_quadratic(similarity_percentage),
            'face_distance': face_distances[0],
            'face_locations': [face_locations1, face_locations2],
            'match_results': match_results,
            'all_face_locations_img1': face_recognition.face_locations(cv2.cvtColor(cv2.imread(img_path1), cv2.COLOR_BGR2RGB)),
            'all_face_locations_img2': face_recognition.face_locations(cv2.cvtColor(cv2.imread(img_path2), cv2.COLOR_BGR2RGB))
        }

        return results

    except Exception as e:
        print(f"Error in face_rec: {traceback.format_exc()}")
        return {"success": False, "message": f"Face recognition failed: {str(e)}"}