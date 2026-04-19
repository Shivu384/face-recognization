from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, require_role
from app.models.user import User
from app.schemas.audit_schema import AuditLogResponse
from app.services import audit_service

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/logs", response_model=list[AuditLogResponse])
def get_audit_logs(
    user_id: int | None = None,
    action: str | None = None,
    resource_type: str | None = None,
    limit: int = 100,
    offset: int = 0,
    current_user: User = Depends(require_role(["admin"])),
    db: Session = Depends(get_db),
):
    """Get audit logs (admin only)."""
    logs = audit_service.get_audit_logs(
        db,
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        limit=limit,
        offset=offset,
    )
    return [AuditLogResponse.model_validate(log) for log in logs]
