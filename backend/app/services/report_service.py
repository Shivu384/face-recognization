import csv
import io
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.models.attendance_session import Attendance, AttendanceSession
from app.models.class_model import Class
from app.models.user import User


def generate_attendance_report(
    db: Session,
    user_id: int | None = None,
    class_id: int | None = None,
    session_id: int | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 1000,
    offset: int = 0,
) -> list[dict[str, Any]]:
    """
    Generate attendance report with filtering options.
    Returns list of attendance records with user and session details.
    """
    q = (
        db.query(Attendance, User, AttendanceSession, Class)
        .join(User, Attendance.user_id == User.id)
        .join(AttendanceSession, Attendance.session_id == AttendanceSession.id)
        .outerjoin(Class, AttendanceSession.class_id == Class.id)
    )
    
    if user_id is not None:
        q = q.filter(Attendance.user_id == user_id)
    if session_id is not None:
        q = q.filter(Attendance.session_id == session_id)
    if class_id is not None:
        q = q.filter(AttendanceSession.class_id == class_id)
    if start_date is not None:
        try:
            start_dt = datetime.fromisoformat(start_date)
            q = q.filter(Attendance.recognized_at >= start_dt)
        except ValueError:
            pass
    if end_date is not None:
        try:
            end_dt = datetime.fromisoformat(end_date)
            q = q.filter(Attendance.recognized_at <= end_dt)
        except ValueError:
            pass
    
    results = q.order_by(Attendance.recognized_at.desc()).offset(offset).limit(limit).all()
    
    report = []
    for attendance, user, session, class_obj in results:
        report.append({
            "attendance_id": attendance.id,
            "user_id": user.id,
            "user_email": user.email,
            "user_role": user.role,
            "session_id": session.id,
            "session_name": session.name,
            "class_id": class_obj.id if class_obj else None,
            "class_name": class_obj.name if class_obj else None,
            "recognized_at": attendance.recognized_at.isoformat(),
            "session_started_at": session.started_at.isoformat() if session.started_at else None,
            "session_ended_at": session.ended_at.isoformat() if session.ended_at else None,
        })
    
    return report


def generate_csv_export(
    db: Session,
    user_id: int | None = None,
    class_id: int | None = None,
    session_id: int | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 5000,
) -> str:
    """
    Generate CSV export of attendance records.
    Returns CSV string.
    """
    report = generate_attendance_report(
        db,
        user_id=user_id,
        class_id=class_id,
        session_id=session_id,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )
    
    output = io.StringIO()
    if report:
        fieldnames = [
            "attendance_id",
            "user_id",
            "user_email",
            "user_role",
            "session_id",
            "session_name",
            "class_id",
            "class_name",
            "recognized_at",
            "session_started_at",
            "session_ended_at",
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(report)
    
    return output.getvalue()
