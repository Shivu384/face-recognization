import sqlalchemy as sa
from app.models.base import Base


class AttendanceSession(Base):
    __tablename__ = "attendance_sessions"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(255), nullable=False)
    class_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("classes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    started_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    ended_at = sa.Column(sa.DateTime(timezone=True), nullable=True)


class Attendance(Base):
    __tablename__ = "attendance"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    session_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("attendance_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    recognized_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
