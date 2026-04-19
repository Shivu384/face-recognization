import cv2
import numpy as np
from PIL import Image
import io

# Quality thresholds
MIN_FACE_SIZE = 80
BLUR_THRESHOLD = 100.0


def _pil_to_bgr(image_bytes: bytes) -> np.ndarray:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)


def _laplacian_variance(crop: np.ndarray) -> float:
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def check_quality(image_bytes: bytes, face_bbox: tuple[int, int, int, int] | None) -> tuple[bool, str]:
    """Returns (ok, message). bbox is (x1, y1, x2, y2)."""
    img = _pil_to_bgr(image_bytes)
    h, w = img.shape[:2]

    if face_bbox is None:
        return False, "No face detected"

    x1, y1, x2, y2 = map(int, face_bbox)
    fw, fh = x2 - x1, y2 - y1
    if fw < MIN_FACE_SIZE or fh < MIN_FACE_SIZE:
        return False, f"Face too small (min {MIN_FACE_SIZE}px)"

    crop = img[max(0, y1) : min(h, y2), max(0, x1) : min(w, x2)]
    if crop.size == 0:
        return False, "Invalid face region"
    var = _laplacian_variance(crop)
    if var < BLUR_THRESHOLD:
        return False, f"Image too blurry (sharpness {var:.0f} < {BLUR_THRESHOLD})"

    return True, "OK"


_cascade = None


def _get_face_cascade() -> cv2.CascadeClassifier:
    global _cascade
    if _cascade is None:
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        _cascade = cv2.CascadeClassifier(cascade_path)
    return _cascade


def _detect_single_face_bbox(img: np.ndarray) -> tuple[int, int, int, int] | None:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    detector = _get_face_cascade()
    faces = detector.detectMultiScale(
        gray,
        scaleFactor=1.15,
        minNeighbors=8,
        minSize=(MIN_FACE_SIZE, MIN_FACE_SIZE),
    )
    if len(faces) == 0:
        return None
    if len(faces) > 1:
        # Sort by area (w*h) descending to find the dominant face
        sorted_faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
        largest_area = sorted_faces[0][2] * sorted_faces[0][3]
        second_area = sorted_faces[1][2] * sorted_faces[1][3]
        # Only reject if the second face is at least 40% the size of the largest
        # (i.e. truly two people, not a false positive from noise)
        if second_area > largest_area * 0.4:
            return (-1, -1, -1, -1)
        # Otherwise, use the largest detection (the real face)
        x, y, w, h = sorted_faces[0]
        return int(x), int(y), int(x + w), int(y + h)
    x, y, w, h = faces[0]
    return int(x), int(y), int(x + w), int(y + h)


def _embedding_from_face_crop(crop: np.ndarray) -> list[float]:
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (32, 16), interpolation=cv2.INTER_AREA)
    vec = resized.astype(np.float32).reshape(-1)
    vec /= 255.0
    norm = float(np.linalg.norm(vec))
    if norm > 0:
        vec /= norm
    return vec.tolist()


def get_embedding_and_bbox(image_bytes: bytes):
    """
    Uses OpenCV Haar cascade to detect one face and compute a simple 512-D embedding.
    Returns (embedding_list, bbox, error_message).
    embedding_list is list of 512 floats or None.
    bbox is (x1, y1, x2, y2) or None.
    """
    img = _pil_to_bgr(image_bytes)
    if img is None or img.size == 0:
        return None, None, "Invalid image"

    bbox = _detect_single_face_bbox(img)
    if bbox is None:
        return None, None, "No face detected"
    if bbox == (-1, -1, -1, -1):
        return None, None, "Multiple faces detected (one face only)"

    x1, y1, x2, y2 = bbox
    crop = img[max(0, y1):y2, max(0, x1):x2]
    if crop.size == 0:
        return None, None, "Invalid face region"

    ok, msg = check_quality(image_bytes, bbox)
    if not ok:
        return None, None, msg

    embedding = _embedding_from_face_crop(crop)
    if len(embedding) != 512:
        return None, None, "Embedding dimension invalid"

    return embedding, bbox, None


def get_embedding_for_recognition(image_bytes: bytes) -> list[float] | None:
    """
    Extract 512-D embedding from exactly one face for recognition.
    Returns embedding list or None if no face / multiple faces.
    """
    img = _pil_to_bgr(image_bytes)
    if img is None or img.size == 0:
        return None

    bbox = _detect_single_face_bbox(img)
    if bbox is None or bbox == (-1, -1, -1, -1):
        return None

    x1, y1, x2, y2 = bbox
    crop = img[max(0, y1):y2, max(0, x1):x2]
    if crop.size == 0:
        return None

    embedding = _embedding_from_face_crop(crop)
    if len(embedding) != 512:
        return None
    return embedding
