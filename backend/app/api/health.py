from fastapi import APIRouter, status
from app.database import verify_connection

router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK)
def health():
    db_ok = verify_connection()
    return {
        "status": "ok",
        "database": "connected" if db_ok else "disconnected",
    }
