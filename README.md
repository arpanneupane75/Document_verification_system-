# Nepali OCR and Document Verification System

## Overview

This project implements a comprehensive document verification system tailored primarily for Nepali citizenship and ID cards. It integrates multiple advanced AI technologies including Optical Character Recognition (OCR) for Nepali and English languages, face recognition, fingerprint detection, and document classification.

The system is designed to automate and secure identity verification by analyzing uploaded document images and real-time captured validation images. It is implemented as a Django web application with a clean user interface for document submission and detailed verification results display.

---

## Features

- **Multilingual OCR:** Specialized Trocr models for Nepali and English text extraction.  
- **Face Recognition:** Uses facial embeddings to compare document photo with a validation image.  
- **Fingerprint Detection:** YOLOv8 models trained to detect security features like printed logos and thumbprints on document images.  
- **Document Classification:** A ResNet-based classifier to identify document types from images.  
- **Web Interface:** Django-powered forms for uploading documents and viewing results.  
- **Session Management:** Stores results in sessions for multi-step workflows.  
- **Camera Validation:** Validates video frames for blur, brightness, distance, and blink detection to ensure live user verification.


# Project Screenshots

## Screenshots

### Homepage

![Homepage](screenshots/homepage.png)  
*The landing page where users can navigate to verification and document upload.*

---

### Document Upload Page

![Document Upload](screenshots/document_upload.png)  
*Form for uploading front and back images of citizenship or ID card along with validation images.*

## Verification Results

This section showcases the results of the verification process for both ID Card and Citizenship documents.

### ID Card Verification Results

- The system verifies key security features on the ID card, such as logos and holograms.
- Face recognition compares the ID photo with the live image.
- OCR extracts text data for verification.
- Fingerprint detection (if applicable) highlights the thumbprint presence.

#### Sample ID Card Verification Screenshot

![ID Card Verification Result](screenshots/idcard_verification.png)

### Citizenship Verification Results

- The system verifies security elements on both front and back images of the citizenship document.
- Face recognition compares the citizenship photo with the live capture.
- OCR extracts textual fields like name, citizenship number, gender, and father’s name.
- Fingerprint detection verifies the presence of thumbprints and other security marks.

#### Sample Citizenship Verification Screenshot

![Citizenship Verification Result](screenshots/citizenship_verification.png)



## Technology Stack

| Component               | Technology/Library               |
|------------------------|--------------------------------|
| Backend Framework       | Django                         |
| OCR                    | Huggingface Transformers (Trocr) |
| Face Recognition       | Face_recognition library        |
| Fingerprint Detection  | Ultralytics YOLOv8              |
| Document Classification| PyTorch (ResNet)                |
| Frontend               | Django Templates + Bootstrap 4  |
| Database               | SQLite (development)            |
| Python Version         | 3.10                           |

---

## Project Structure

```bash
.
├── citizenship/
│   ├── document_verification/
│   │   └── inference/
│   │       ├── backend_use.py
│   │       ├── trocr_english.py
│   │       └── trocr_nepali.py
│   ├── finger/
│   │   ├── front_best.pt
│   │   └── back_best.pt
│   ├── static/
│   ├── templates/
│   │   ├── users/
│   │   │   └── citizenship_details.html
│   │   ├── idcard.html
│   │   ├── index.html
│   │   ├── results.html
│   │   └── verify.html
│   ├── forms.py
│   ├── models.py
│   └── views.py
├── db.sqlite3
├── manage.py
└── requirements.txt
```

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/arpanneupane75/nepali-ocr-verification.git
cd nepali-ocr-verification
```
### 2. Create and Activate a Python Virtual Environment

It is highly recommended to use a virtual environment to manage project-specific dependencies and avoid conflicts.

```bash
# Create a new virtual environment named 'venv310'
python3 -m venv venv310

# Activate the environment
# On macOS or Linux:
source venv310/bin/activate

# On Windows:
venv310\Scripts\activate
```
### 3. Install required packages
```bash
pip install -r requirements.txt
```

### 4. Apply migrations and create a superuser

```bash
python manage.py migrate
python manage.py createsuperuser

```
### 5. Download and place model files
- [Nepali OCR Model Files (Google Drive)](https://drive.google.com/drive/folders/1rjHBUjDJAwNAuaevrZa7RMujwjWXZUOJ?usp=drive_link)
- [Additional Model Files (Google Drive)](https://drive.google.com/drive/folders/1EAE6bRMMTRR-ORY1WIg5NnTvaopeo0mJ?usp=drive_link)


### 6. Run the Django development server
```bash
python manage.py runserver
```
### Usage Instructions
Open your browser at http://localhost:8000/

Use the homepage to upload front and back images of citizenship or ID card.

Submit a validation image (live captured photo).

The system will process the document, running OCR, face recognition, fingerprint detection, and classification in the backend.

Results will display on a dedicated results page with detailed analysis.
<!-- 
### Detailed Module Description

## OCR Module
Uses Huggingface Trocr models customized for Nepali (trocr_nepali.py) and English (trocr_english.py).

Extracts text fields from document images.

Outputs are compared against document field definitions from JSON files to extract and verify fields.

## Face Recognition Module
Compares faces from the document’s front image and a live validation image.

Returns similarity percentages, face distances, and matching results.

## Fingerprint Detection
Utilizes YOLOv8 models trained specifically to detect security features:

Front side: Printed logo, silver patch, stamped logo

Back side: Thumb print

Detection results help verify document authenticity.

## Document Classification
A ResNet-based classifier analyzes document images and predicts document type probabilities.

Helps to automate document type recognition. -->

### Module Descriptions

-   **Document Classification**
    -   **Purpose**: To automatically identify the document type from an image (e.g., "Citizenship Front").
    -   **Technology**: ResNet-based image classifier.

-   **OCR (Optical Character Recognition)**
    -   **Purpose**: To extract all text from the document.
    -   **Technology**: Separate TrOCR (Transformer) models for high-accuracy Nepali and English text recognition.
    -   **Process**: Extracted text is mapped to document fields defined in a JSON file.

-   **Fingerprint & Security Feature Detection**
    -   **Purpose**: To verify document authenticity by finding key security features.
    -   **Technology**: Custom-trained YOLOv8 object detection models.
    -   **Targets**:
        -   **Front**: Printed logo, silver patch, stamped logo.
        -   **Back**: Thumbprint area.

-   **Face Recognition**
    -   **Purpose**: To verify the holder's identity by matching the document photo to a live image.
    -   **Technology**: `face_recognition` library.
    -   **Process**: Compares facial embeddings and returns a similarity score and match result.


### API Endpoints

The web application exposes the following URL endpoints to handle the verification workflow:
```

| URL                   | HTTP Method | Description                                                  |
| --------------------- | :---------: | ------------------------------------------------------------ |
| `/`                   |    `GET`    | Renders the main homepage of the application.                |
| `/verify/`            |    `GET`    | Displays the page with the form for uploading document images. |
| `/citizenship_details/`|   `POST`    | Submits the user-filled citizenship details form.            |
| `/submit_data/`       |   `POST`    | Handles the primary submission of citizenship data for full verification. |
| `/submit_idcard_data/`|   `POST`    | Handles the submission of general ID card data for verification. |
| `/results/`           |    `GET`    | Displays the final, detailed results of the verification process. |
```

## Contributing

Contributions from the community are welcome and highly appreciated! If you have an idea for an improvement or a bug fix, please feel free to contribute.

To get started, please follow these standard steps:

1.  **Fork the Repository**
    -   Create your own copy of this repository on your GitHub account.

2.  **Create a Feature Branch**
    -   Create a new branch from `main` to house your changes.
    ```bash
    git checkout -b feature/your-amazing-feature
    ```

3.  **Commit Your Changes**
    -   Make your modifications and commit them with a clear, descriptive message.
    ```bash
    git commit -m 'feat: Add some amazing feature'
    ```

4.  **Push to Your Branch**
    -   Push your local branch to your forked repository on GitHub.
    ```bash
    git push origin feature/your-amazing-feature
    ```

5.  **Open a Pull Request**
    -   Navigate to the original repository and open a pull request to merge your changes into the `main` branch. Please provide a detailed description of the changes you have made.

## Contact

For any questions, feedback, or inquiries, please feel free to reach out.

**Arpan Neupane**
-   **Email**: [arpanneupane75@gmail.com](mailto:arpanneupane75@gmail.com)
-   **GitHub**: [github.com/arpanneupane75](https://github.com/arpanneupane75)
-   **LinkedIn**: [linkedin.com/in/arpan-neupane-232a861b2](https://linkedin.com/in/arpan-neupane-232a861b2)    