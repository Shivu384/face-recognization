from typing import Any

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def log_action(
    db: Session,
    user_id: int | None,
    action: str,
    resource_type: str | None = None,
    resource_id: int | None = None,
    details: str | None = None,
    ip_address: str | None = None,
) -> AuditLog:
    """
    Log an audit action.
    
    Args:
        db: Database session
        user_id: ID of user performing action (None for system actions)
        action: Action being performed (e.g., "user.created", "report.exported")
        resource_type: Type of resource affected (e.g., "user", "class")
        resource_id: ID of resource affected
        details: Additional details as text
        ip_address: IP address of request
    """
    log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=ip_address,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def get_audit_logs(
    db: Session,
    user_id: int | None = None,
    action: str | None = None,
    resource_type: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[AuditLog]:
    """Get audit logs with filtering."""
    q = db.query(AuditLog)
    
    if user_id is not None:
        q = q.filter(AuditLog.user_id == user_id)
    if action is not None:
        q = q.filter(AuditLog.action == action)
    if resource_type is not None:
        q = q.filter(AuditLog.resource_type == resource_type)
    
    return q.order_by(AuditLog.created_at.desc()).offset(offset).limit(limit).all()
