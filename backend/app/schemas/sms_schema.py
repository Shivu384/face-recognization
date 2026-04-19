from datetime import datetime
from pydantic import BaseModel


class SMSTemplateCreate(BaseModel):
    name: str
    body: str
    category: str = "general"


class SMSTemplateUpdate(BaseModel):
    name: str | None = None
    body: str | None = None
    category: str | None = None


class SMSTemplateResponse(BaseModel):
    id: int
    name: str
    body: str
    category: str
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True


class SMSSendRequest(BaseModel):
    user_id: int
    phone_number: str
    message: str | None = None
    template_id: int | None = None
    category: str = "general"


class SMSBulkSendRequest(BaseModel):
    user_ids: list[int]
    message: str | None = None
    template_id: int | None = None
    category: str = "general"


class SMSNotificationResponse(BaseModel):
    id: int
    user_id: int
    phone_number: str
    message: str
    status: str
    category: str
    provider_message_id: str | None
    error_message: str | None
    sent_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True


class SMSPreferenceUpdate(BaseModel):
    phone_number: str | None = None
    attendance_alerts: bool | None = None
    session_reminders: bool | None = None
    absentee_alerts: bool | None = None
    enabled: bool | None = None


class SMSPreferenceResponse(BaseModel):
    id: int
    user_id: int
    phone_number: str | None
    attendance_alerts: bool
    session_reminders: bool
    absentee_alerts: bool
    enabled: bool
    updated_at: datetime | None

    class Config:
        from_attributes = True


class SMSStatsResponse(BaseModel):
    total_sent: int
    total_delivered: int
    total_failed: int
    total_pending: int
