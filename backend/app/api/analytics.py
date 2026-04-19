from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, require_role
from app.models.user import User
from app.services import analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/kpis")
def get_kpis(
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    """Get key performance indicators."""
    return analytics_service.get_kpis(db)


@router.get("/trend")
def get_attendance_trend(
    days: int = 30,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    """Get daily attendance trend for the last N days."""
    return analytics_service.get_attendance_trend(db, days=days)


@router.get("/by-class")
def get_attendance_by_class(
    limit: int = 10,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    """Get attendance counts by class."""
    return analytics_service.get_attendance_by_class(db, limit=limit)


@router.get("/by-day-of-week")
def get_attendance_by_day_of_week(
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    """Get attendance counts by day of week."""
    return analytics_service.get_attendance_by_day_of_week(db)


@router.get("/heatmap")
def get_attendance_heatmap(
    days: int = 90,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    """Get daily attendance counts for calendar heatmap."""
    return analytics_service.get_attendance_heatmap(db, days=days)


@router.get("/top-students")
def get_top_students(
    limit: int = 10,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    """Get students with most attendance marks."""
    return analytics_service.get_top_students(db, limit=limit)


@router.get("/session-stats")
def get_session_stats(
    limit: int = 10,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    """Get recent sessions with attendance statistics."""
    return analytics_service.get_session_stats(db, limit=limit)
