import cv2

def detect_face(image_path):
    image = cv2.imread(image_path)
    if image is None:
        return None,None
    height,width=image.shape[:2]
    if max(height,width) >960:
        scale=960/max(height,width)
        image=cv2.resize(
            image,
            (int(width*scale),int(height*scale))
        )
        height, width = image.shape[:2]

    model_path= "face_models/face_detection_yunet_2023mar.onnx"
    detector=cv2.FaceDetectorYN.create(
    model_path,
    "",
    (width,height)
    )
    retval,faces=detector.detect(image)
    if faces is None or len(faces)!=1:
        return None,None
    return image,faces[0]


def extract_embedding(image_path):
    image,face =detect_face(image_path)
    if face is None:
        return None
    model_path = "face_models/face_recognition_sface_2021dec.onnx"
    recognizer = cv2.FaceRecognizerSF.create(
    model_path,
    ""
    )
    aligned_face = recognizer.alignCrop(image, face)
    embedding = recognizer.feature(aligned_face)
    return embedding

def face_similarity(image_path1, image_path2):
    embedding1=extract_embedding(image_path1)
    embedding2=extract_embedding(image_path2)
    if embedding1 is None or embedding2 is None:
        return None
    model_path = "face_models/face_recognition_sface_2021dec.onnx"
    recognizer = cv2.FaceRecognizerSF.create(
        model_path,
        ""
    )
    similarity = recognizer.match(
        embedding1,
        embedding2,
        cv2.FaceRecognizerSF_FR_COSINE
    )
    return round(similarity,4)

def interpret_similarity(similarity):
    if similarity is None:
        return "Comparison unavailable"
    if similarity >=0.50:
        return "High similarity"
    elif similarity >=0.30:
        return "Uncertain - review required"
    else:
        return "Low similarity"


def assess_image_quality(image_path):
    image,face=detect_face(image_path)
    if face is None:
        return None
    x, y, w, h = face[:4].astype(int)
    height, width = image.shape[:2]
    face_region = image[
        max(0, y):min(height, y+h),
        max(0, x):min(width, x+w)
    ]
    if face_region.size==0:
        return None
    gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
    brightness = gray.mean()
    sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
    face_size = min(w, h)
    return {
    "brightness": round(float(brightness), 2),
    "sharpness": round(float(sharpness), 2),
    "face_size": int(face_size)
    }

def calculate_quality_score(quality):
    if quality is None:
        return None
    brightness = quality["brightness"]
    sharpness = quality["sharpness"]
    face_size = quality["face_size"]
    points = 0
    if brightness >=50 and brightness <= 200:
        points += 1
    if sharpness >= 50:
        points += 1
    if face_size >= 80:
        points += 1
    return round(points / 3, 2)

def generate_face_report(pan_path, aadhaar_path, photo_path):

    #Compare PAN photograph with live photograph
    pan_similarity = face_similarity(
        pan_path,
        photo_path
    )

    #Compare Aadhaar photograph with live photograph
    aadhaar_similarity = face_similarity(
        aadhaar_path,
        photo_path
    )

    #Assess image quality
    pan_quality_data = assess_image_quality(pan_path)
    aadhaar_quality_data = assess_image_quality(aadhaar_path)
    photo_quality_data = assess_image_quality(photo_path)

    #Calculate quality scores
    pan_quality = calculate_quality_score(pan_quality_data)
    aadhaar_quality = calculate_quality_score(aadhaar_quality_data)
    photo_quality = calculate_quality_score(photo_quality_data)

    #Check whether sufficient information is available
    if (
        pan_similarity is None
        or aadhaar_similarity is None
        or pan_quality is None
        or aadhaar_quality is None
        or photo_quality is None
        or pan_quality == 0
        or aadhaar_quality == 0
        or photo_quality < 1.0
    ):
        return {
            "face_score": None,
            "review_required": True,
            "message": "Insufficient image quality or facial information"
        }

    # Calculate quality-weighted similarity
    weighted_similarity = (
        pan_similarity * pan_quality
        + aadhaar_similarity * aadhaar_quality
    ) / (pan_quality + aadhaar_quality)

    #Convert similarity into a 0-100 scale
    face_score = round(max(0, weighted_similarity) * 100,2)

    #Identify uncertain comparisons
    review_required = (
        pan_similarity < 0.50
        or aadhaar_similarity < 0.50
        or abs(pan_similarity - aadhaar_similarity) >= 0.20
    )

    #Return facial verification report
    return {
        "pan_similarity": pan_similarity,
        "aadhaar_similarity": aadhaar_similarity,
        "pan_quality": pan_quality,
        "aadhaar_quality": aadhaar_quality,
        "photo_quality": photo_quality,
        "pan_interpretation": interpret_similarity(pan_similarity),
        "aadhaar_interpretation": interpret_similarity(aadhaar_similarity),
        "face_score": face_score,
        "review_required": review_required
    }