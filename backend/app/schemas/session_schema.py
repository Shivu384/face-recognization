from datetime import datetime
from pydantic import BaseModel


class SessionCreate(BaseModel):
    name: str = "Session"
    class_id: int | None = None


class SessionResponse(BaseModel):
    id: int
    name: str
    class_id: int | None = None
    started_at: datetime | None
    ended_at: datetime | None

    class Config:
        from_attributes = True
