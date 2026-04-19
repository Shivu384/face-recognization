from datetime import datetime
from pydantic import BaseModel


class ClassResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    created_at: datetime | None = None
    created_by_id: int | None = None

    class Config:
        from_attributes = True


class ClassCreate(BaseModel):
    name: str
    description: str | None = None


class ClassUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class EnrollmentResponse(BaseModel):
    id: int
    class_id: int
    user_id: int
    enrolled_at: datetime | None = None

    class Config:
        from_attributes = True


class EnrollmentCreate(BaseModel):
    user_id: int


class EnrollmentBulkCreate(BaseModel):
    user_ids: list[int]
