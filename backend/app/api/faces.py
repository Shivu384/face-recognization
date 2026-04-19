from fastapi import APIRouter, Depends, File, Form, HTTPException, status, UploadFile
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, get_current_user
from app.models.user import User
from app.models.face_registration import FaceRegistration
from app.schemas.face import FaceRegisterResult, FaceRegistrationResponse
from app.services.face_service import get_embedding_and_bbox
from app.services.minio_service import upload_face_image, get_object_url

router = APIRouter(prefix="/faces", tags=["faces"])
MAX_ANGLES = 5


@router.post("/register", response_model=FaceRegisterResult)
def register_face(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    angle_index: int = Form(0),
):
    if angle_index < 0 or angle_index >= MAX_ANGLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"angle_index must be 0-{MAX_ANGLES - 1}",
        )
    content_type = file.content_type or "image/jpeg"
    if not content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an image",
        )
    image_bytes = file.file.read()
    if not image_bytes:
        return FaceRegisterResult(success=False, message="Empty file", angle_index=angle_index)
    
    # Prevent DoS - limit file size to 10MB
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large (max 10MB)",
        )

    embedding, bbox, err = get_embedding_and_bbox(image_bytes)
    if err is not None:
        return FaceRegisterResult(success=False, message=err, angle_index=angle_index)

    image_path = upload_face_image(current_user.id, angle_index, image_bytes, content_type)

    existing = (
        db.query(FaceRegistration)
        .filter(
            FaceRegistration.user_id == current_user.id,
            FaceRegistration.angle_index == angle_index,
        )
        .first()
    )
    if existing:
        existing.embedding = embedding
        existing.image_path = image_path
        db.commit()
        db.refresh(existing)
        reg = existing
    else:
        reg = FaceRegistration(
            user_id=current_user.id,
            embedding=embedding,
            image_path=image_path,
            angle_index=angle_index,
        )
        db.add(reg)
        db.commit()
        db.refresh(reg)

    url = get_object_url(reg.image_path)
    return FaceRegisterResult(
        success=True,
        message="OK",
        angle_index=angle_index,
        bbox=bbox,
        registration=FaceRegistrationResponse(
            id=reg.id,
            user_id=reg.user_id,
            image_path=reg.image_path,
            angle_index=reg.angle_index,
            image_url=url,
        ),
    )


@router.get("/", response_model=list[FaceRegistrationResponse])
def list_my_faces(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(FaceRegistration)
        .filter(FaceRegistration.user_id == current_user.id)
        .order_by(FaceRegistration.angle_index)
        .all()
    )
    return [
        FaceRegistrationResponse(
            id=r.id,
            user_id=r.user_id,
            image_path=r.image_path,
            angle_index=r.angle_index,
            image_url=get_object_url(r.image_path),
        )
        for r in rows
    ]
