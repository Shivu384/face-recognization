from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.class_schema import (
    ClassCreate,
    ClassResponse,
    ClassUpdate,
    EnrollmentBulkCreate,
    EnrollmentCreate,
    EnrollmentResponse,
)
from app.schemas.user_schema import UserResponse
from app.services import class_service

router = APIRouter(prefix="/classes", tags=["classes"])


@router.get("/", response_model=list[ClassResponse])
def list_classes(
    limit: int = 100,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    classes = class_service.list_classes(db, limit=limit, offset=offset)
    return [ClassResponse.model_validate(c) for c in classes]


@router.get("/{class_id}", response_model=ClassResponse)
def get_class(
    class_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    c = class_service.get_class(db, class_id)
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")
    return ClassResponse.model_validate(c)


@router.post("/", response_model=ClassResponse)
def create_class(
    body: ClassCreate,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    c = class_service.create_class(
        db,
        name=body.name,
        description=body.description,
        created_by_id=current_user.id,
    )
    return ClassResponse.model_validate(c)


@router.patch("/{class_id}", response_model=ClassResponse)
def update_class(
    class_id: int,
    body: ClassUpdate,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    c = class_service.update_class(
        db,
        class_id,
        name=body.name,
        description=body.description,
    )
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")
    return ClassResponse.model_validate(c)


@router.delete("/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class(
    class_id: int,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    if not class_service.delete_class(db, class_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")
    return None


@router.get("/{class_id}/enrollments")
def list_enrollments(
    class_id: int,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    if not class_service.get_class(db, class_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")
    rows = class_service.list_enrollments(db, class_id)
    return [
        {"enrollment": EnrollmentResponse.model_validate(e), "user": UserResponse.model_validate(u)}
        for e, u in rows
    ]


@router.post("/{class_id}/enrollments", response_model=EnrollmentResponse)
def add_enrollment(
    class_id: int,
    body: EnrollmentCreate,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    e = class_service.add_enrollment(db, class_id, body.user_id)
    if not e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")
    return EnrollmentResponse.model_validate(e)


@router.post("/{class_id}/enrollments/bulk")
def add_enrollments_bulk(
    class_id: int,
    body: EnrollmentBulkCreate,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    if not class_service.get_class(db, class_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")
    added = class_service.add_enrollments_bulk(db, class_id, body.user_ids)
    return {"enrolled": len(added), "enrollments": [EnrollmentResponse.model_validate(e) for e in added]}


@router.delete("/{class_id}/enrollments/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_enrollment(
    class_id: int,
    user_id: int,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    if not class_service.remove_enrollment(db, class_id, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Enrollment not found")
    return None
