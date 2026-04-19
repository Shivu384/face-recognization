from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.session_schema import SessionCreate, SessionResponse
from app.services.session_service import (
    create_session,
    end_session,
    get_active_session,
    list_sessions,
)

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("/active", response_model=SessionResponse | None)
def active_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = get_active_session(db)
    return SessionResponse.model_validate(session) if session else None


@router.get("/", response_model=list[SessionResponse])
def list_sessions_route(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [SessionResponse.model_validate(s) for s in list_sessions(db)]


@router.post("/", response_model=SessionResponse)
def create_session_route(
    body: SessionCreate,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    session = create_session(db, body.name, class_id=body.class_id)
    return SessionResponse.model_validate(session)


@router.patch("/{session_id}/end", response_model=SessionResponse)
def end_session_route(
    session_id: int,
    current_user: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    session = end_session(db, session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return SessionResponse.model_validate(session)
