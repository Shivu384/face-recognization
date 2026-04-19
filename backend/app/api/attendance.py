from datetime import timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.attendance_schema import (
    MarkAttendanceRequest,
    MarkAttendanceResponse,
    AttendanceEvent,
    AttendanceHistoryItem,
)
from app.services.attendance_service import attendance_history
from app.services.attendance_service import list_attendance_for_session
from app.services.attendance_service import mark_attendance
from app.services.session_service import get_active_session
from app.websocket import broadcast_attendance_async

router = APIRouter(prefix="/attendance", tags=["attendance"])


@router.post("/mark", response_model=MarkAttendanceResponse)
async def mark_attendance_route(
    body: MarkAttendanceRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    active = get_active_session(db)
    if not active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active session. Start a session first.",
        )
    if body.session_id != active.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session is not active or does not exist",
        )

    record, already_marked = mark_attendance(db, body.session_id, body.user_id)
    if already_marked:
        return MarkAttendanceResponse(
            marked=False,
            already_marked=True,
            message="Already marked in the last 30 minutes",
        )

    user = db.query(User).filter(User.id == body.user_id).first()
    email = user.email if user else ""
    
    # Ensure datetime is in UTC and properly formatted
    utc_time = record.recognized_at.replace(tzinfo=timezone.utc) if record.recognized_at.tzinfo is None else record.recognized_at.astimezone(timezone.utc)
    formatted_time = utc_time.isoformat()

    await broadcast_attendance_async(
        session_id=record.session_id,
        user_id=record.user_id,
        email=email,
        recognized_at=formatted_time,
        attendance_id=record.id,
    )

    return MarkAttendanceResponse(
        marked=True,
        already_marked=False,
        attendance_id=record.id,
        recognized_at=utc_time,
        message="Marked",
        email=email,
    )


@router.get("/session/{session_id}", response_model=list[AttendanceEvent])
def list_attendance_route(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = list_attendance_for_session(db, session_id)
    events = []
    for a, u in rows:
        # Ensure datetime is in UTC
        utc_time = a.recognized_at.replace(tzinfo=timezone.utc) if a.recognized_at.tzinfo is None else a.recognized_at.astimezone(timezone.utc)
        events.append(AttendanceEvent(
            session_id=a.session_id,
            user_id=a.user_id,
            email=u.email,
            recognized_at=utc_time,
            attendance_id=a.id,
        ))
    return events


@router.get("/history", response_model=list[AttendanceHistoryItem])
def attendance_history_route(
    user_id: int | None = None,
    class_id: int | None = None,
    session_id: int | None = None,
    limit: int = 100,
    offset: int = 0,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    rows = attendance_history(
        db,
        user_id=user_id,
        class_id=class_id,
        session_id=session_id,
        limit=limit,
        offset=offset,
    )
    history = []
    for a, u, s, cls in rows:
        # Ensure datetime is in UTC
        utc_time = a.recognized_at.replace(tzinfo=timezone.utc) if a.recognized_at.tzinfo is None else a.recognized_at.astimezone(timezone.utc)
        history.append(AttendanceHistoryItem(
            attendance_id=a.id,
            user_id=a.user_id,
            email=u.email,
            session_id=a.session_id,
            session_name=s.name,
            class_id=s.class_id,
            class_name=cls.name if cls else None,
            recognized_at=utc_time,
        ))
    return history
