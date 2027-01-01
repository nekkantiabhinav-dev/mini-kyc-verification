# Mini KYC Verification System

A Python backend prototype that combines REST APIs, PostgreSQL, optical character recognition (OCR) and pretrained facial-recognition models to compare customer details with identity-document images and a webcam photograph.

The application generates a weighted verification score, a detailed comparison breakdown and a manual-review indicator. It is designed as a portfolio project for learning backend development and applied computer vision.

> **Scope:** This is an educational prototype, not a production KYC service. It does not establish legal identity, authenticate government-issued documents or perform liveness detection.

## Features

- Two REST endpoints for customer registration and document verification.
- PostgreSQL customer records through Django's ORM.
- Multipart image upload with Django REST Framework serializers.
- Name and date-of-birth extraction using Tesseract OCR.
- Normalized name similarity and exact date-of-birth comparison.
- Local webcam capture with OpenCV.
- Face detection with YuNet and face embeddings with SFace.
- Cosine similarity, image-quality assessment and quality-weighted facial comparison.
- Overall score with a 20% name, 20% DOB and 60% facial contribution.
- Structured JSON results, validation errors and a manual-review flag.

## Architecture

```mermaid
flowchart TD
    A[Postman: Customer name and DOB] --> B[POST /api/customers/]
    B --> C[Customer serializer and Django ORM]
    C --> D[(PostgreSQL: Customer record)]
    E[PAN and Aadhaar images] --> G[POST verification endpoint]
    F[Webcam photograph] --> G
    D -->|Customer ID| G
    G --> H[Validate and save uploads]
    H --> I[OCR: PAN and Aadhaar]
    H --> J[YuNet + SFace: All three images]
    I --> K[Name and DOB comparison]
    J --> L[Cosine similarity and image quality]
    K --> M[Weighted scoring and review rules]
    L --> M
    M --> N[JSON verification report]
```

Customer information and relative image paths are saved in PostgreSQL; the image files themselves are stored in the local `media/` directory. The verification report is generated and returned by the API, not stored in a dedicated results table.

## Technology stack

| Technology | Purpose |
|---|---|
| Python | Application and verification logic |
| Django + Django REST Framework | Routing, serializers, HTTP endpoints and responses |
| PostgreSQL + Psycopg | Relational storage and database connectivity |
| Django ORM | Python-based database operations |
| Tesseract + Pytesseract | OCR engine and Python interface |
| Pillow | Image handling for OCR |
| OpenCV + NumPy | Webcam capture, image processing and model inference |
| YuNet (ONNX) | Face detection and facial landmarks |
| SFace (ONNX) | Face alignment, embeddings and cosine similarity |
| `difflib`, `re`, `datetime` | Name similarity, date extraction and normalization |
| Postman | API testing without a frontend |

The face models are pretrained. The project uses OpenCV for inference; it does not train a neural network or require TensorFlow.

## Project structure

```text
mini_kyc/
├── config/
│   ├── settings.py            # Application and database configuration
│   └── urls.py                # API routing
├── customers/
│   ├── migrations/            # Database schema history
│   ├── models.py              # Customer model
│   ├── serializers.py         # Input validation and serialization
│   ├── views.py               # API request handling
│   ├── ocr.py                 # OCR and field extraction
│   ├── verification.py        # Text comparison and weighted scoring
│   └── face_verification.py   # Face and image-quality comparison
├── capture_photo.py           # Local webcam capture utility
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

Local-only directories and files include `face_models/` (downloaded model weights), `media/` (uploaded images), `test_documents/` (private testing materials), `venv/` and captured photographs. They are not intended for the public repository.

## Installation and setup

The application was tested on macOS (Apple Silicon) with Python 3.15, Django 6.1.4, PostgreSQL, Tesseract 5.5.5 and OpenCV 5.1.0. Package versions and native dependency availability may differ on other platforms.

### 1. Prerequisites

- Python and pip
- A running PostgreSQL server (see [PostgreSQL downloads](https://www.postgresql.org/download/))
- Tesseract OCR installed separately from Python (see [Tesseract installation documentation](https://tesseract-ocr.github.io/tessdoc/Installation.html))
- A webcam, if using the capture script

Verify that the OCR executable is on your PATH:

```bash
tesseract --version
```

### 2. Clone and install dependencies

Replace `<repository-url>` with the URL of this repository.

```bash
git clone <repository-url> mini_kyc
cd mini_kyc
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the virtual environment with `venv\Scripts\activate` in Command Prompt or `.\venv\Scripts\Activate.ps1` in PowerShell.

### 3. Download the pretrained face models

Model weights are downloaded separately from the upstream OpenCV Zoo project; they are not bundled in the public source repository.

| Model | Exact filename | Official model page |
|---|---|---|
| YuNet | `face_detection_yunet_2023mar.onnx` | [Face detection](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) |
| SFace | `face_recognition_sface_2021dec.onnx` | [Face recognition](https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface) |

Create the model directory in the project root:

```bash
mkdir -p face_models
```

Download the actual ONNX binaries (not Git LFS pointer text files) and save them with the exact filenames listed above:

```text
face_models/
├── face_detection_yunet_2023mar.onnx
└── face_recognition_sface_2021dec.onnx
```

Refer to each upstream model's license and documentation for its terms of use. The current Python code loads these relative paths, so run the application from the project root.

### 4. Configure PostgreSQL

Create a database called `mini_kyc_db`, for example using pgAdmin. Make sure the database server is running and the configured user can connect and create tables.

The defaults in `config/settings.py` are:

| Setting | Value |
|---|---|
| Database engine | `django.db.backends.postgresql` |
| Database name | `mini_kyc_db` |
| Database user | `postgres` |
| Host | `localhost` |
| Port | `5432` |
| Password | `DB_PASSWORD` environment variable |

If your database name, user or port differs, adjust the corresponding non-secret setting locally.

On macOS with zsh, set the password without placing it in the source code or shell command history:

```bash
read -rs 'DB_PASSWORD?Enter PostgreSQL password: '
export DB_PASSWORD
```

For other shells, set `DB_PASSWORD` using the appropriate environment-variable mechanism before running Django. The password must be set in each new shell session used to start the application.

The project also accepts `DJANGO_SECRET_KEY` and `DJANGO_DEBUG` environment variables. The default secret and debug setting are development-only. To generate a session-specific Django secret key on macOS:

```bash
export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
```

Do not put real passwords or production secrets in `settings.py` or commit them to Git.

### 5. Apply migrations and check the project

```bash
python manage.py migrate
python manage.py check
```

Migration files are included in the source code, so a fresh checkout does not need `makemigrations` unless the models are changed. The `migrate` command also tests whether Django can connect to PostgreSQL.

### 6. Run the local server

```bash
python manage.py runserver
```

Use the following endpoints to check the application:

- `http://127.0.0.1:8000/welcome/`
- `http://127.0.0.1:8000/health/`

The root path `/` is not configured. This is a backend-only application; use Postman to send requests.

### 7. Capture a photograph

In a separate terminal, activate the same virtual environment and run the capture script from the project root:

```bash
python capture_photo.py
```

- **Space:** save the current webcam frame as `captured_photo.jpg`.
- **Q:** close the camera preview without capturing.

Grant camera permission if prompted. Webcam capture is a local desktop utility, not browser-based capture or proof of liveness.

## API reference

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/welcome/` | Welcome message |
| GET | `/health/` | Basic server health check |
| POST | `/api/customers/` | Create a customer |
| POST | `/api/customers/<customer_id>/verify/` | Upload documents, compare and return a report |

### API 1 — Create customer

In Postman, choose **POST**, select **Body → raw → JSON**, and send the following illustrative, fictional data:

```json
{
  "name": "Example User",
  "dob": "2000-01-15"
}
```

**201 Created**

```json
{
  "id": 1,
  "name": "Example User",
  "dob": "2000-01-15"
}
```

Use the returned customer ID in the next request. The actual ID depends on the database.

### API 2 — Upload documents and verify

Send a `POST` request to `/api/customers/1/verify/`, replacing `1` with the ID returned by API 1.

In Postman, select **Body → form-data**, set all three keys to type **File**, and choose your own authorized test images.

| Key | Type | Required | Description |
|---|---|---|---|
| `pan` | File | Yes | PAN document image |
| `aadhaar` | File | Yes | Aadhaar document image |
| `photo` | File | Yes | Captured customer photograph |

Postman sets the multipart content-type and boundary automatically. The OCR parser is intended for controlled sample images containing a `Name:` label and a date in `DD/MM/YYYY` or `DD-MM-YYYY` format. The sample document files are not provided in the public repository.

**200 OK — illustrative response**

```json
{
  "message": "Document comparison completed",
  "customer_id": 1,
  "verification_report": {
    "pan_name_score": 100.0,
    "pan_dob_score": 100.0,
    "aadhaar_name_score": 100.0,
    "aadhaar_dob_score": 100.0,
    "name_score": 100.0,
    "dob_score": 100.0,
    "face_score": 76.42,
    "face_report": {
      "pan_similarity": 0.8078,
      "aadhaar_similarity": 0.7205,
      "pan_quality": 1.0,
      "aadhaar_quality": 1.0,
      "photo_quality": 1.0,
      "pan_interpretation": "High similarity",
      "aadhaar_interpretation": "High similarity",
      "face_score": 76.42,
      "review_required": false
    },
    "review_required": false,
    "overall_score": 85.85
  }
}
```

These numbers illustrate the response schema and scoring logic; they are not accuracy measurements or evidence of a real person's identity. Scores vary with the input. When a requisite comparison is unavailable, the report can contain `null` values and a review flag.

### HTTP responses

| Status | Meaning |
|---|---|
| `200 OK` | Comparison processing completed; a report was returned |
| `201 Created` | Customer record created |
| `400 Bad Request` | Invalid or missing required input |
| `404 Not Found` | Customer ID does not exist |
| `405 Method Not Allowed` | Unsupported HTTP method |
| `500 Internal Server Error` | A handled document-storage, OCR or verification processing failure, or another server error |

The images are saved before OCR and facial processing. A later processing error does not automatically roll back the uploaded files or customer image paths.

## Verification approach

### 1. OCR and text matching

Pillow opens each document, then Pytesseract invokes the Tesseract engine. The parser extracts the text following `Name:` and searches for the first date-like string. This is a simple, layout-dependent extraction strategy rather than a general PAN/Aadhaar parser.

- **Name:** normalize case and whitespace, then use Python's `SequenceMatcher` to calculate a similarity ratio on a 0–100 scale.
- **DOB:** normalize the parsed string and stored date into date objects. Exact equality gives 100; a mismatch gives 0.
- **Unavailable data:** a value that cannot be extracted or compared returns `None` (`null` in JSON), distinct from a mismatch.

The PAN and Aadhaar name scores are averaged into one name score. Their DOB scores are averaged into one DOB score. Both component scores must be available for an average to be calculated.

### 2. Face comparison

1. OpenCV reads each image and scales down large images while preserving aspect ratio.
2. YuNet detects a single face and its facial landmarks; no face or multiple faces makes the comparison unavailable.
3. SFace aligns the face and extracts a 128-dimensional numerical embedding.
4. Cosine similarity compares the webcam embedding independently against the PAN and Aadhaar embeddings.

The raw facial similarity is not a probability of identity. The implementation uses the following provisional interpretation bands:

| Cosine similarity | Interpretation |
|---|---|
| `>= 0.50` | High similarity |
| `>= 0.30` and `< 0.50` | Uncertain — review required |
| `< 0.30` | Low similarity |

### 3. Image quality and facial score

Each detected face region is assessed using three simple criteria:

| Metric | Configured criterion |
|---|---|
| Mean grayscale brightness | 50–200 |
| Variance of Laplacian (sharpness) | At least 50 |
| Smaller face-box dimension | At least 80 pixels |

Each passing criterion contributes one point. The quality score is the number of points divided by three, rounded to two decimal places. For the comparison to proceed, both document images must have nonzero quality scores, and the webcam image must score 1.0.

```text
weighted_similarity =
    (pan_similarity * pan_quality + aadhaar_similarity * aadhaar_quality)
    / (pan_quality + aadhaar_quality)

face_score = round(max(0, weighted_similarity) * 100, 2)
```

This reduces the relative influence of a poorer-quality document image. It is a heuristic, not an independently validated biometric-quality model; acceptable quality does not guarantee accurate recognition.

### 4. Overall score and review rules

| Factor | Weight | Maximum contribution |
|---|---:|---:|
| Name similarity | 20% | 20 points |
| DOB match | 20% | 20 points |
| Facial comparison | 60% | 60 points |
| **Total** | **100%** | **100 points** |

```text
overall_score = (name_score * 0.20)
              + (dob_score * 0.20)
              + (face_score * 0.60)
```

For example, name and DOB scores of 100 and a facial score of 76.42 give an overall score of 85.85 after rounding. If any component is unavailable, no overall score is returned.

The separate `review_required` flag is raised if:

- A facial comparison or requisite image-quality measurement is unavailable or fails the configured conditions.
- Either document's facial similarity is below 0.50, or the two similarities differ by at least 0.20.
- Either extracted DOB does not exactly match the stored DOB.
- The average name score is unavailable or below 80.
- The overall score is unavailable.

The overall score is a heuristic similarity indicator, not a calibrated confidence probability or an automatic KYC approval. All weights and thresholds are prototype design choices rather than validated operational settings.

## Testing

The project was manually exercised through Postman on a local development setup, including:

- Valid registration and matching document data.
- Incorrect date of birth and mismatched names or photographs.
- A lower-quality document image.
- Missing required upload fields.
- Registration input validation and unsupported HTTP methods.

Both registration and verification endpoints were also retested after extracting the cleaned project into a fresh virtual environment. This is manual functional testing, not a comprehensive automated test suite or a formal accuracy evaluation.

## Limitations and future improvements

- Expand OCR extraction to support diverse document layouts, languages, date formats and errors.
- Add calibrated, independently evaluated comparison and quality thresholds.
- Implement liveness and document-authenticity checks separately from face similarity.
- Add authentication, authorization and secure document access, retention and deletion policies.
- Add automated unit and integration tests, structured logging and a human-review workflow.
- Optimize repeated model loading and add robust processing and storage cleanup.
- Develop an optional browser-based interface for document upload and camera capture.

## Security and privacy

This repository is intended to contain source code and documentation only, not customer identity data.

- Do not publish personal photographs, PAN/Aadhaar documents, captured images, database exports, credentials or real customer records.
- Keep `media/`, `test_documents/`, captured images, downloaded model weights and local settings/secrets outside Git tracking through `.gitignore`.
- Provide your own synthetic or explicitly authorized local test images. Local test images are not distributed with the public project.
- Store database credentials in environment variables. Development defaults such as `DEBUG=True` and the fallback Django secret are for local use only.
- The API has no project-specific access controls for identity data and must not be deployed as a public identity-verification service as-is.

## Author

**Abhinav Nekkanti**

Portfolio project focused on Python backend development, REST API design, relational databases, OCR and applied computer vision.
