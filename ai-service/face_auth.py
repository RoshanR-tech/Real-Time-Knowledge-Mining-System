
from pathlib import Path
from typing import Any, Dict

import cv2
import numpy as np


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"

DETECTOR_MODEL = MODEL_DIR / "face_detection_yunet_2023mar.onnx"
RECOGNIZER_MODEL = MODEL_DIR / "face_recognition_sface_2021dec.onnx"

# Face matching threshold
FACE_MATCH_THRESHOLD = 0.363

# Face detection settings
DETECTION_CONFIDENCE = 0.7
NMS_THRESHOLD = 0.3
TOP_K = 5000


# ============================================================
# CHECK MODEL FILES
# ============================================================

if not DETECTOR_MODEL.exists():
    raise FileNotFoundError(
        f"Face detection model not found: {DETECTOR_MODEL}"
    )

if not RECOGNIZER_MODEL.exists():
    raise FileNotFoundError(
        f"Face recognition model not found: {RECOGNIZER_MODEL}"
    )


# ============================================================
# LOAD MODELS
# ============================================================

face_detector = cv2.FaceDetectorYN_create(
    str(DETECTOR_MODEL),
    "",
    (320, 320),
    DETECTION_CONFIDENCE,
    NMS_THRESHOLD,
    TOP_K
)

face_recognizer = cv2.FaceRecognizerSF_create(
    str(RECOGNIZER_MODEL),
    ""
)

print("YuNet face detector loaded successfully.")
print("SFace face recognizer loaded successfully.")


# ============================================================
# EXTRACT FACE EMBEDDING
# ============================================================

def extract_face_embedding(image_bytes: bytes) -> list:

    if not image_bytes:
        raise ValueError("Uploaded image is empty.")

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError(
            "Could not decode the uploaded image. "
            "Please upload a valid JPEG or PNG."
        )

    height, width = image.shape[:2]

    if width < 100 or height < 100:
        raise ValueError(
            "Image resolution is too small. "
            "Please upload a clearer image."
        )

    # Update detector dimensions to match uploaded image
    face_detector.setInputSize((width, height))

    # Detect faces
    _, faces = face_detector.detect(image)

    if faces is None or len(faces) == 0:
        raise ValueError(
            "No face detected. Please use a clear, "
            "front-facing photograph with good lighting."
        )

    if len(faces) > 1:
        raise ValueError(
            "Multiple faces detected. Please upload "
            "an image containing only one person."
        )

    # Align and crop the detected face
    aligned_face = face_recognizer.alignCrop(
        image,
        faces[0]
    )

    if aligned_face is None:
        raise ValueError(
            "Could not align the detected face. "
            "Please try another photograph."
        )

    # Extract face features
    embedding = face_recognizer.feature(
        aligned_face
    )

    if embedding is None:
        raise ValueError(
            "Could not extract face features."
        )

    embedding = embedding.flatten().astype(
        np.float32
    )

    if not np.all(np.isfinite(embedding)):
        raise ValueError(
            "Invalid face features generated."
        )

    return embedding.tolist()


# ============================================================
# COMPARE TWO FACE EMBEDDINGS
# ============================================================

def compare_faces(
    stored_embedding: list,
    new_embedding: list
) -> Dict[str, Any]:

    stored = np.asarray(
        stored_embedding,
        dtype=np.float32
    ).reshape(1, -1)

    new = np.asarray(
        new_embedding,
        dtype=np.float32
    ).reshape(1, -1)

    if stored.shape != new.shape or stored.size == 0:
        raise ValueError(
            "Face embeddings are invalid or incompatible."
        )

    similarity = float(
        face_recognizer.match(
            stored,
            new,
            cv2.FaceRecognizerSF_FR_COSINE
        )
    )

    return {
        "match": similarity >= FACE_MATCH_THRESHOLD,
        "similarity": round(similarity, 4),
        "threshold": FACE_MATCH_THRESHOLD
    }


# ============================================================
# VERIFY FACE
# ============================================================

def verify_face(
    image_bytes: bytes,
    stored_embedding: list
) -> Dict[str, Any]:

    new_embedding = extract_face_embedding(
        image_bytes
    )

    result = compare_faces(
        stored_embedding,
        new_embedding
    )

    return {
        "authenticated": result["match"],
        "similarity": result["similarity"],
        "threshold": result["threshold"],
        "message": (
            "Face verification successful."
            if result["match"]
            else "Face does not match."
        )
    }
