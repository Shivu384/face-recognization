import os
import uuid
from pathlib import Path
from typing import Optional

from fastapi import HTTPException, status
from fastapi.responses import FileResponse

# Create storage directory
STORAGE_DIR = Path("storage/face_images")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def save_face_image(user_id: int, angle_index: int, image_bytes: bytes, content_type: str = "image/jpeg") -> str:
    """Save face image to local file system and return relative path"""
    filename = f"{user_id}_{angle_index}_{uuid.uuid4().hex}.jpg"
    file_path = STORAGE_DIR / str(user_id) / filename
    
    # Create user directory if needed
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Save file
    with open(file_path, "wb") as f:
        f.write(image_bytes)
    
    # Return relative path for storage in database
    return str(file_path)


def get_face_image(image_path: str) -> FileResponse:
    """Serve face image file"""
    if not os.path.exists(image_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )
    
    return FileResponse(
        path=image_path,
        media_type="image/jpeg",
        filename=os.path.basename(image_path)
    )


def get_image_url(image_path: str) -> str:
    """Generate URL for accessing the image"""
    if not os.path.exists(image_path):
        return None
    
    filename = os.path.basename(image_path)
    return f"/api/files/face_images/{filename}"


def ensure_storage_dir() -> None:
    """Ensure storage directory exists"""
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
