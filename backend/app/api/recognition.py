from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, get_current_user
from app.models.user import User
from app.schemas.recognition import RecognizeResponse
from app.services.recognition_service import recognize

router = APIRouter(prefix="/recognition", tags=["recognition"])


@router.post("/recognize", response_model=RecognizeResponse)
def recognize_face(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
):
    content = file.file.read()
    if not content:
        return RecognizeResponse(matched=False, message="Empty file")
    
    # Prevent DoS - limit file size to 10MB
    if len(content) > 10 * 1024 * 1024:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large (max 10MB)",
        )

    user_id, distance = recognize(content, db)
    if user_id is None:
        return RecognizeResponse(matched=False, message="No match")

    user = db.query(User).filter(User.id == user_id).first()
    email = user.email if user else None
    return RecognizeResponse(
        matched=True,
        user_id=user_id,
        email=email,
        distance=distance,
        message="Match",
    )
