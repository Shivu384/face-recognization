from datetime import datetime
from pydantic import BaseModel


class MarkAttendanceRequest(BaseModel):
    session_id: int
    user_id: int


class MarkAttendanceResponse(BaseModel):
    marked: bool
    already_marked: bool
    attendance_id: int | None = None
    recognized_at: datetime | None = None
    message: str = ""
    email: str | None = None


class AttendanceEvent(BaseModel):
    session_id: int
    user_id: int
    email: str
    recognized_at: datetime
    attendance_id: int


class AttendanceHistoryItem(BaseModel):
    attendance_id: int
    user_id: int
    email: str
    session_id: int
    session_name: str
    class_id: int | None
    class_name: str | None
    recognized_at: datetime
