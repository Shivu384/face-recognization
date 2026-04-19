import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.config import settings
from app.models.sms_notification import SMSNotification, SMSPreference, SMSTemplate
from app.models.user import User

logger = logging.getLogger(__name__)


def _send_via_provider(phone_number: str, message: str) -> tuple[bool, str | None, str | None]:
    """
    Send SMS via configured provider (Twilio).
    Returns (success, provider_message_id, error_message).
    """
    if not settings.twilio_account_sid or not settings.twilio_auth_token:
        logger.warning("Twilio credentials not configured — SMS will be queued only")
        return True, "local-queue", None

    try:
        from twilio.rest import Client

        client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
        tw_message = client.messages.create(
            body=message,
            from_=settings.twilio_phone_number,
            to=phone_number,
        )
        return True, tw_message.sid, None
    except Exception as exc:
        logger.error("Twilio send failed: %s", exc)
        return False, None, str(exc)


# ---------------------------------------------------------------------------
# Template CRUD
# ---------------------------------------------------------------------------

def create_template(db: Session, name: str, body: str, category: str = "general") -> SMSTemplate:
    template = SMSTemplate(name=name, body=body, category=category)
    db.add(template)
    db.commit()
    db.refresh(template)
    return template


def get_templates(db: Session, category: str | None = None) -> list[SMSTemplate]:
    q = db.query(SMSTemplate)
    if category:
        q = q.filter(SMSTemplate.category == category)
    return q.order_by(SMSTemplate.name).all()


def get_template(db: Session, template_id: int) -> SMSTemplate | None:
    return db.query(SMSTemplate).filter(SMSTemplate.id == template_id).first()


def update_template(db: Session, template_id: int, **kwargs) -> SMSTemplate | None:
    template = get_template(db, template_id)
    if not template:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(template, key):
            setattr(template, key, value)
    db.commit()
    db.refresh(template)
    return template


def delete_template(db: Session, template_id: int) -> bool:
    template = get_template(db, template_id)
    if not template:
        return False
    db.delete(template)
    db.commit()
    return True


# ---------------------------------------------------------------------------
# Send SMS
# ---------------------------------------------------------------------------

def _resolve_message(db: Session, message: str | None, template_id: int | None) -> str | None:
    """Return message text, preferring explicit message over template."""
    if message:
        return message
    if template_id:
        template = get_template(db, template_id)
        if template:
            return template.body
    return None


def send_sms(
    db: Session,
    user_id: int,
    phone_number: str,
    message: str | None = None,
    template_id: int | None = None,
    category: str = "general",
) -> SMSNotification:
    body = _resolve_message(db, message, template_id)
    if not body:
        body = "No message content provided."

    notification = SMSNotification(
        user_id=user_id,
        phone_number=phone_number,
        message=body,
        template_id=template_id,
        status="pending",
        category=category,
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)

    success, provider_id, error = _send_via_provider(phone_number, body)
    notification.status = "delivered" if success else "failed"
    notification.provider_message_id = provider_id
    notification.error_message = error
    notification.sent_at = datetime.now(timezone.utc) if success else None
    db.commit()
    db.refresh(notification)
    return notification


def send_bulk_sms(
    db: Session,
    user_ids: list[int],
    message: str | None = None,
    template_id: int | None = None,
    category: str = "general",
) -> list[SMSNotification]:
    results: list[SMSNotification] = []
    for uid in user_ids:
        pref = get_preference(db, uid)
        if not pref or not pref.phone_number or not pref.enabled:
            continue
        notification = send_sms(
            db,
            user_id=uid,
            phone_number=pref.phone_number,
            message=message,
            template_id=template_id,
            category=category,
        )
        results.append(notification)
    return results


# ---------------------------------------------------------------------------
# Notification history
# ---------------------------------------------------------------------------

def get_notifications(
    db: Session,
    user_id: int | None = None,
    status: str | None = None,
    category: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[SMSNotification]:
    q = db.query(SMSNotification)
    if user_id is not None:
        q = q.filter(SMSNotification.user_id == user_id)
    if status:
        q = q.filter(SMSNotification.status == status)
    if category:
        q = q.filter(SMSNotification.category == category)
    return q.order_by(SMSNotification.created_at.desc()).offset(offset).limit(limit).all()


def get_sms_stats(db: Session) -> dict:
    total = db.query(SMSNotification).count()
    delivered = db.query(SMSNotification).filter(SMSNotification.status == "delivered").count()
    failed = db.query(SMSNotification).filter(SMSNotification.status == "failed").count()
    pending = db.query(SMSNotification).filter(SMSNotification.status == "pending").count()
    return {
        "total_sent": total,
        "total_delivered": delivered,
        "total_failed": failed,
        "total_pending": pending,
    }


# ---------------------------------------------------------------------------
# Preferences
# ---------------------------------------------------------------------------

def get_preference(db: Session, user_id: int) -> SMSPreference | None:
    return db.query(SMSPreference).filter(SMSPreference.user_id == user_id).first()


def upsert_preference(db: Session, user_id: int, **kwargs) -> SMSPreference:
    pref = get_preference(db, user_id)
    if pref:
        for key, value in kwargs.items():
            if value is not None and hasattr(pref, key):
                setattr(pref, key, value)
    else:
        pref = SMSPreference(user_id=user_id, **{k: v for k, v in kwargs.items() if v is not None})
        db.add(pref)
    db.commit()
    db.refresh(pref)
    return pref


# ---------------------------------------------------------------------------
# Event-driven helpers (called from other services)
# ---------------------------------------------------------------------------

def notify_attendance_marked(db: Session, user_id: int, session_name: str) -> SMSNotification | None:
    pref = get_preference(db, user_id)
    if not pref or not pref.enabled or not pref.attendance_alerts or not pref.phone_number:
        return None
    message = f"Attendance confirmed for session '{session_name}'."
    return send_sms(db, user_id, pref.phone_number, message=message, category="attendance")


def notify_session_reminder(db: Session, user_id: int, session_name: str) -> SMSNotification | None:
    pref = get_preference(db, user_id)
    if not pref or not pref.enabled or not pref.session_reminders or not pref.phone_number:
        return None
    message = f"Reminder: Session '{session_name}' is starting soon."
    return send_sms(db, user_id, pref.phone_number, message=message, category="reminder")


def notify_absentee(db: Session, user_id: int, session_name: str) -> SMSNotification | None:
    pref = get_preference(db, user_id)
    if not pref or not pref.enabled or not pref.absentee_alerts or not pref.phone_number:
        return None
    message = f"Alert: Absence recorded for session '{session_name}'."
    return send_sms(db, user_id, pref.phone_number, message=message, category="absentee")
