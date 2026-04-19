from datetime import datetime, timedelta
from typing import Any

import sqlalchemy as sa
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.attendance_session import Attendance, AttendanceSession
from app.models.class_model import Class, Enrollment
from app.models.user import User


def get_kpis(db: Session) -> dict[str, Any]:
    """
    Get key performance indicators:
    - Total users (students)
    - Total classes
    - Total sessions
    - Total attendance marks
    - Average attendance rate
    """
    total_students = db.query(func.count(User.id)).filter(User.role == "student").scalar() or 0
    total_classes = db.query(func.count(Class.id)).scalar() or 0
    total_sessions = db.query(func.count(AttendanceSession.id)).scalar() or 0
    total_attendance = db.query(func.count(Attendance.id)).scalar() or 0

    # Calculate average attendance rate (attended / expected)
    # Expected = sessions with class_id * enrolled students
    sessions_with_class = (
        db.query(AttendanceSession)
        .filter(AttendanceSession.class_id.isnot(None))
        .all()
    )
    
    expected_total = 0
    for session in sessions_with_class:
        enrolled_count = (
            db.query(func.count(Enrollment.id))
            .filter(Enrollment.class_id == session.class_id)
            .scalar() or 0
        )
        expected_total += enrolled_count
    
    attendance_rate = (total_attendance / expected_total * 100) if expected_total > 0 else 0

    return {
        "total_students": total_students,
        "total_classes": total_classes,
        "total_sessions": total_sessions,
        "total_attendance": total_attendance,
        "attendance_rate": round(attendance_rate, 2),
    }


def get_attendance_trend(db: Session, days: int = 30) -> list[dict[str, Any]]:
    """
    Get daily attendance count for the last N days.
    Returns list of {date: str, count: int}
    """
    since = datetime.utcnow() - timedelta(days=days)
    
    # Get attendance counts grouped by date
    result = (
        db.query(
            func.date(Attendance.recognized_at).label("date"),
            func.count(Attendance.id).label("count"),
        )
        .filter(Attendance.recognized_at >= since)
        .group_by(func.date(Attendance.recognized_at))
        .order_by(func.date(Attendance.recognized_at))
        .all()
    )
    
    return [{"date": str(row.date), "count": row.count} for row in result]


def get_attendance_by_class(db: Session, limit: int = 10) -> list[dict[str, Any]]:
    """
    Get attendance counts by class.
    Returns list of {class_id: int, class_name: str, count: int}
    """
    result = (
        db.query(
            Class.id.label("class_id"),
            Class.name.label("class_name"),
            func.count(Attendance.id).label("count"),
        )
        .join(AttendanceSession, Class.id == AttendanceSession.class_id)
        .join(Attendance, AttendanceSession.id == Attendance.session_id)
        .group_by(Class.id, Class.name)
        .order_by(func.count(Attendance.id).desc())
        .limit(limit)
        .all()
    )
    
    return [
        {"class_id": row.class_id, "class_name": row.class_name, "count": row.count}
        for row in result
    ]


def get_attendance_by_day_of_week(db: Session) -> list[dict[str, Any]]:
    """
    Get attendance counts by day of week (0=Sunday, 6=Saturday).
    Returns list of {day: int, day_name: str, count: int}
    """
    day_names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    
    # SQLite strftime('%w', ...) returns 0=Sunday, 6=Saturday
    dow_expr = func.cast(func.strftime("%w", Attendance.recognized_at), sa.Integer)
    result = (
        db.query(
            dow_expr.label("day"),
            func.count(Attendance.id).label("count"),
        )
        .group_by(dow_expr)
        .order_by(dow_expr)
        .all()
    )
    
    return [
        {"day": int(row.day), "day_name": day_names[int(row.day)], "count": row.count}
        for row in result
    ]


def get_attendance_heatmap(db: Session, days: int = 90) -> list[dict[str, Any]]:
    """
    Get daily attendance counts for calendar heatmap.
    Returns list of {date: str, count: int}
    """
    since = datetime.utcnow() - timedelta(days=days)
    
    result = (
        db.query(
            func.date(Attendance.recognized_at).label("date"),
            func.count(Attendance.id).label("count"),
        )
        .filter(Attendance.recognized_at >= since)
        .group_by(func.date(Attendance.recognized_at))
        .order_by(func.date(Attendance.recognized_at))
        .all()
    )
    
    return [{"date": str(row.date), "count": row.count} for row in result]


def get_top_students(db: Session, limit: int = 10) -> list[dict[str, Any]]:
    """
    Get students with most attendance marks.
    Returns list of {user_id: int, email: str, count: int}
    """
    result = (
        db.query(
            User.id.label("user_id"),
            User.email.label("email"),
            func.count(Attendance.id).label("count"),
        )
        .join(Attendance, User.id == Attendance.user_id)
        .filter(User.role == "student")
        .group_by(User.id, User.email)
        .order_by(func.count(Attendance.id).desc())
        .limit(limit)
        .all()
    )
    
    return [
        {"user_id": row.user_id, "email": row.email, "count": row.count}
        for row in result
    ]


def get_session_stats(db: Session, limit: int = 10) -> list[dict[str, Any]]:
    """
    Get recent sessions with attendance stats.
    Returns list of {session_id, session_name, class_name, attendance_count, started_at}
    """
    result = (
        db.query(
            AttendanceSession.id.label("session_id"),
            AttendanceSession.name.label("session_name"),
            Class.name.label("class_name"),
            func.count(Attendance.id).label("attendance_count"),
            AttendanceSession.started_at,
        )
        .outerjoin(Class, AttendanceSession.class_id == Class.id)
        .outerjoin(Attendance, AttendanceSession.id == Attendance.session_id)
        .group_by(
            AttendanceSession.id,
            AttendanceSession.name,
            Class.name,
            AttendanceSession.started_at,
        )
        .order_by(AttendanceSession.started_at.desc())
        .limit(limit)
        .all()
    )
    
    return [
        {
            "session_id": row.session_id,
            "session_name": row.session_name,
            "class_name": row.class_name,
            "attendance_count": row.attendance_count,
            "started_at": row.started_at.isoformat() if row.started_at else None,
        }
        for row in result
    ]
