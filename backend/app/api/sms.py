from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.sms_schema import (
    SMSBulkSendRequest,
    SMSNotificationResponse,
    SMSPreferenceResponse,
    SMSPreferenceUpdate,
    SMSSendRequest,
    SMSStatsResponse,
    SMSTemplateCreate,
    SMSTemplateResponse,
    SMSTemplateUpdate,
)
from app.services import sms_service

router = APIRouter(prefix="/sms", tags=["sms"])


# ---------------------------------------------------------------------------
# Templates (admin/teacher)
# ---------------------------------------------------------------------------

@router.post("/templates", response_model=SMSTemplateResponse)
def create_template(
    body: SMSTemplateCreate,
    _: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    return sms_service.create_template(db, body.name, body.body, body.category)


@router.get("/templates", response_model=list[SMSTemplateResponse])
def list_templates(
    category: str | None = None,
    _: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    return sms_service.get_templates(db, category)


@router.put("/templates/{template_id}", response_model=SMSTemplateResponse)
def update_template(
    template_id: int,
    body: SMSTemplateUpdate,
    _: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    result = sms_service.update_template(
        db, template_id,
        name=body.name, body=body.body, category=body.category,
    )
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found")
    return result


@router.delete("/templates/{template_id}")
def delete_template(
    template_id: int,
    _: User = Depends(require_role(["admin"])),
    db: Session = Depends(get_db),
):
    if not sms_service.delete_template(db, template_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found")
    return {"status": "deleted"}


# ---------------------------------------------------------------------------
# Send SMS (admin/teacher)
# ---------------------------------------------------------------------------

@router.post("/send", response_model=SMSNotificationResponse)
def send_sms(
    body: SMSSendRequest,
    _: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    return sms_service.send_sms(
        db,
        user_id=body.user_id,
        phone_number=body.phone_number,
        message=body.message,
        template_id=body.template_id,
        category=body.category,
    )


@router.post("/send-bulk", response_model=list[SMSNotificationResponse])
def send_bulk_sms(
    body: SMSBulkSendRequest,
    _: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    return sms_service.send_bulk_sms(
        db,
        user_ids=body.user_ids,
        message=body.message,
        template_id=body.template_id,
        category=body.category,
    )


# ---------------------------------------------------------------------------
# Notification history
# ---------------------------------------------------------------------------

@router.get("/notifications", response_model=list[SMSNotificationResponse])
def list_notifications(
    user_id: int | None = None,
    status_filter: str | None = None,
    category: str | None = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role not in ("admin", "teacher"):
        user_id = current_user.id
    return sms_service.get_notifications(
        db, user_id=user_id, status=status_filter, category=category,
        limit=limit, offset=offset,
    )


@router.get("/stats", response_model=SMSStatsResponse)
def get_stats(
    _: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    return sms_service.get_sms_stats(db)


# ---------------------------------------------------------------------------
# Preferences (any authenticated user for own prefs)
# ---------------------------------------------------------------------------

@router.get("/preferences", response_model=SMSPreferenceResponse | None)
def get_my_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return sms_service.get_preference(db, current_user.id)


@router.put("/preferences", response_model=SMSPreferenceResponse)
def update_my_preferences(
    body: SMSPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return sms_service.upsert_preference(
        db, current_user.id,
        phone_number=body.phone_number,
        attendance_alerts=body.attendance_alerts,
        session_reminders=body.session_reminders,
        absentee_alerts=body.absentee_alerts,
        enabled=body.enabled,
    )
