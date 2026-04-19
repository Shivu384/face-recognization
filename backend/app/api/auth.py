from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import APIKeyCookie
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, get_current_user, require_role
from app.schemas.auth import LoginRequest, RegisterRequest, UserResponse
from app.services.auth_service import (
    get_user_by_email,
    login_user,
    refresh_tokens,
    blacklist_refresh_token,
    decode_token,
    register_user,
)

router = APIRouter(prefix="/auth", tags=["auth"])
refresh_cookie = APIKeyCookie(name="refresh_token", auto_error=False)
limiter = Limiter(key_func=get_remote_address)


@router.post("/register", response_model=UserResponse)
@limiter.limit("5/hour")
def register(
    request: Request,
    body: RegisterRequest,
    db: Session = Depends(get_db),
):
    if get_user_by_email(db, body.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    user = register_user(db, body.email, body.password, body.role)
    return user


@router.post("/login")
@limiter.limit("10/minute")
def login(
    request: Request,
    body: LoginRequest,
    db: Session = Depends(get_db),
):
    result = login_user(db, body.email, body.password)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    user, access_token, refresh_token, _ = result
    return {
        "user": UserResponse.model_validate(user),
        "access_token": access_token,
        "refresh_token": refresh_token,
    }


@router.post("/refresh")
def refresh(
    db: Session = Depends(get_db),
    refresh_token: str | None = Depends(refresh_cookie),
):
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token required",
        )
    result = refresh_tokens(db, refresh_token)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    user, access_token, new_refresh_token, _ = result
    return {
        "user": UserResponse.model_validate(user),
        "access_token": access_token,
        "refresh_token": new_refresh_token,
    }


@router.post("/logout")
def logout(refresh_token: str | None = Depends(refresh_cookie)):
    if refresh_token:
        payload = decode_token(refresh_token)
        if payload and payload.jti and payload.type == "refresh":
            blacklist_refresh_token(payload.jti)
    return {"status": "ok"}


@router.get("/me", response_model=UserResponse)
def me(current_user=Depends(get_current_user)):
    return current_user


@router.get("/admin-only")
def admin_only(_=Depends(require_role(["admin"]))):
    return {"message": "Admin access granted"}
