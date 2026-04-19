from sqlalchemy.orm import Session

from app.models.attendance_session import AttendanceSession


def create_session(db: Session, name: str, class_id: int | None = None) -> AttendanceSession:
    session = AttendanceSession(name=name, class_id=class_id)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def end_session(db: Session, session_id: int) -> AttendanceSession | None:
    session = db.query(AttendanceSession).filter(AttendanceSession.id == session_id).first()
    if not session:
        return None
    from datetime import datetime, timezone
    session.ended_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(session)
    return session


def get_active_session(db: Session) -> AttendanceSession | None:
    return (
        db.query(AttendanceSession)
        .filter(AttendanceSession.ended_at.is_(None))
        .order_by(AttendanceSession.started_at.desc())
        .first()
    )


def list_sessions(db: Session, limit: int = 50) -> list[AttendanceSession]:
    return (
        db.query(AttendanceSession)
        .order_by(AttendanceSession.started_at.desc())
        .limit(limit)
        .all()
    )
