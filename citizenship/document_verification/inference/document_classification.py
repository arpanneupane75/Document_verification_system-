
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
import traceback # Import for detailed error messages
from django.conf import settings  
import os


BASE_DIR = settings.BASE_DIR if hasattr(settings, 'BASE_DIR') else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Load model
# model_path = "/Users/arpanneupane75/Final/test/citizenship/document_verification/document classifier/best_model_4class.keras"
model_path = os.path.join(BASE_DIR, "test", "citizenship", "document_verification", "document classifier", "best_model_4class.keras")
try:
    print(f"Attempting to load model from: {model_path}")
    model = tf.keras.models.load_model(model_path)
    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
    print("Model loaded successfully.")
except Exception as e:
    print(f"Error loading model: {traceback.format_exc()}")
    model = None # Set to None if loading fails

img_height, img_width = 500, 500
class_labels = ["citizenship_back", "citizenship_front", "id_card", "random"]

# Load and predict
def document_predict(image_path):
    """
    Predicts the class of a document image.

    Args:
        image_path (str): Path to the image.

    Returns:
        dict: A dictionary mapping class labels to probabilities,
              or None if an error occurred.
    """
    try:
        if model is None:
            raise ValueError("Model not loaded.  Check the model path.")

        print(f"Attempting to load image: {image_path}")
        img = tf.keras.preprocessing.image.load_img(image_path, target_size=(img_height, img_width))
        img_array = tf.keras.preprocessing.image.img_to_array(img)

        # Check image shape to make sure its read properly
        print(f"Image shape: {img_array.shape}")

        img_array = tf.image.rgb_to_grayscale(img_array)
        img_array = tf.image.grayscale_to_rgb(img_array)

        img_array = tf.keras.applications.resnet50.preprocess_input(img_array) #Double check this preprocess to avoid errors
        img_array = np.expand_dims(img_array, axis=0)

        prediction = model.predict(img_array)
        class_probabilities = prediction[0]

        predicted_class = np.argmax(prediction, axis=1)[0]
        predicted_label = class_labels[predicted_class]

        dict_probabilities = dict(zip(class_labels, class_probabilities))

        # Comment out plotting if running on a server without a display
        #plt.imshow(img)
        #plt.title(f"Predicted: {predicted_label}")
        #plt.axis('off')
        #plt.show()

        return dict_probabilities

    except Exception as e:
        print(f"Error in document_predict for image {image_path}: {traceback.format_exc()}")
        return None

# Example usage:
# output = document_predict("input/images/aachal.jpg")
# if output: #Check if the output exists
#     for key, value in output.items():
#         print(f"{key}: {value:.2f}")
# else:
#     print("Document Predict Failed") # Showed the message