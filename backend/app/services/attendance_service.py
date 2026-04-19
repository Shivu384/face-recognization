from datetime import timedelta
import logging
from sqlalchemy.orm import Session

from app.config import settings
from app.models.attendance_session import Attendance, AttendanceSession
from app.models.class_model import Class
from app.models.user import User

DEDUP_WINDOW_SECONDS = 30 * 60  # 30 minutes
REDIS_DEDUP_PREFIX = "attendance_dedup:"

_logger = logging.getLogger(__name__)

# In-memory fallback when Redis is unavailable
_memory_dedup: set[str] = set()
_redis_available: bool | None = None  # None = not yet checked


def get_redis():
    global _redis_available
    try:
        from redis import Redis
        r = Redis.from_url(settings.redis_url, decode_responses=True, socket_connect_timeout=2)
        r.ping()
        _redis_available = True
        return r
    except Exception:
        if _redis_available is not False:
            _logger.warning("Redis unavailable - using in-memory attendance deduplication")
        _redis_available = False
        return None


def mark_attendance(
    db: Session,
    session_id: int,
    user_id: int,
) -> tuple[Attendance | None, bool]:
    """
    Mark attendance for user in session. Uses Redis to avoid duplicate marks
    within the 30-minute window. Returns (attendance_record, already_marked).
    """
    r = get_redis()
    key = f"{REDIS_DEDUP_PREFIX}{session_id}:{user_id}"
    
    if r is not None:
        # Redis available - use it for deduplication
        if r.set(key, "1", nx=True, ex=DEDUP_WINDOW_SECONDS):
            record = Attendance(session_id=session_id, user_id=user_id)
            db.add(record)
            db.commit()
            db.refresh(record)
            return record, False
        return None, True
    else:
        # Redis unavailable - use in-memory fallback
        if key not in _memory_dedup:
            _memory_dedup.add(key)
            record = Attendance(session_id=session_id, user_id=user_id)
            db.add(record)
            db.commit()
            db.refresh(record)
            return record, False
        return None, True


def get_active_session(db: Session) -> AttendanceSession | None:
    return (
        db.query(AttendanceSession)
        .filter(AttendanceSession.ended_at.is_(None))
        .order_by(AttendanceSession.started_at.desc())
        .first()
    )


def list_attendance_for_session(
    db: Session,
    session_id: int,
    limit: int = 100,
) -> list[tuple[Attendance, User]]:
    rows = (
        db.query(Attendance, User)
        .join(User, Attendance.user_id == User.id)
        .filter(Attendance.session_id == session_id)
        .order_by(Attendance.recognized_at.desc())
        .limit(limit)
        .all()
    )
    return [(a, u) for a, u in rows]


def attendance_history(
    db: Session,
    user_id: int | None = None,
    class_id: int | None = None,
    session_id: int | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[tuple[Attendance, User, AttendanceSession, Class | None]]:
    q = (
        db.query(Attendance, User, AttendanceSession)
        .join(User, Attendance.user_id == User.id)
        .join(AttendanceSession, Attendance.session_id == AttendanceSession.id)
    )
    if user_id is not None:
        q = q.filter(Attendance.user_id == user_id)
    if session_id is not None:
        q = q.filter(Attendance.session_id == session_id)
    if class_id is not None:
        q = q.filter(AttendanceSession.class_id == class_id)
    rows = (
        q.order_by(Attendance.recognized_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    out = []
    for a, u, s in rows:
        cls = db.query(Class).filter(Class.id == s.class_id).first() if s.class_id else None
        out.append((a, u, s, cls))
    return out
