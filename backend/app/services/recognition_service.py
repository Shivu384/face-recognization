import numpy as np
from sqlalchemy.orm import Session

from app.models.face_registration import FaceRegistration
from app.services.face_service import get_embedding_for_recognition

COSINE_DISTANCE_THRESHOLD = 0.5


def _cosine_distance(a: list[float], b: list[float]) -> float:
    """Return cosine distance (1 - cosine_similarity). Range: 0 (identical) to 2."""
    va = np.array(a, dtype=np.float32)
    vb = np.array(b, dtype=np.float32)
    dot = float(np.dot(va, vb))
    norm_a = float(np.linalg.norm(va))
    norm_b = float(np.linalg.norm(vb))
    if norm_a == 0 or norm_b == 0:
        return 2.0
    return 1.0 - dot / (norm_a * norm_b)


def recognize(image_bytes: bytes, db: Session) -> tuple[int | None, float | None]:
    """
    Get embedding from image, find best matching user by cosine distance.
    Returns (user_id, distance) or (None, None) if no match below threshold.
    """
    embedding = get_embedding_for_recognition(image_bytes)
    if not embedding or len(embedding) != 512:
        return None, None

    registrations = db.query(FaceRegistration).all()
    if not registrations:
        return None, None

    best_user_id = None
    best_dist = float("inf")

    for reg in registrations:
        dist = _cosine_distance(embedding, reg.embedding)
        if dist < best_dist:
            best_dist = dist
            best_user_id = reg.user_id

    if best_dist > COSINE_DISTANCE_THRESHOLD:
        return None, None
    return int(best_user_id), float(best_dist)
