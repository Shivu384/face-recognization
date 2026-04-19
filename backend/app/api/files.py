import os
from pathlib import Path
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse

router = APIRouter(prefix="/files", tags=["files"])

# Use absolute path for storage directory
STORAGE_DIR = Path(__file__).parent.parent.parent / "storage" / "face_images"


@router.get("/face_images/{filename}")
def get_face_image(filename: str):
    """Serve face image file"""
    # Search for the file in user directories
    for user_dir in STORAGE_DIR.iterdir():
        if user_dir.is_dir():
            file_path = user_dir / filename
            if file_path.exists():
                return FileResponse(
                    path=file_path,
                    media_type="image/jpeg",
                    filename=filename
                )
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Image not found"
    )
