from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, require_role
from app.models.user import User
from app.services import audit_service, report_service

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/attendance")
def get_attendance_report(
    user_id: int | None = None,
    class_id: int | None = None,
    session_id: int | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 1000,
    offset: int = 0,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    """Get attendance report as JSON with filtering options."""
    report = report_service.generate_attendance_report(
        db,
        user_id=user_id,
        class_id=class_id,
        session_id=session_id,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    return {"count": len(report), "records": report}


@router.get("/attendance/export")
def export_attendance_csv(
    request: Request,
    user_id: int | None = None,
    class_id: int | None = None,
    session_id: int | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 5000,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    """Export attendance report as CSV file."""
    csv_data = report_service.generate_csv_export(
        db,
        user_id=user_id,
        class_id=class_id,
        session_id=session_id,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )
    
    # Log the export action
    filters = []
    if user_id:
        filters.append(f"user_id={user_id}")
    if class_id:
        filters.append(f"class_id={class_id}")
    if session_id:
        filters.append(f"session_id={session_id}")
    if start_date:
        filters.append(f"start_date={start_date}")
    if end_date:
        filters.append(f"end_date={end_date}")
    
    audit_service.log_action(
        db,
        user_id=current_user.id,
        action="report.exported",
        resource_type="attendance",
        details=f"Exported CSV with filters: {', '.join(filters) if filters else 'none'}",
        ip_address=request.client.host if request.client else None,
    )
    
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=attendance_report.csv"
        },
    )
