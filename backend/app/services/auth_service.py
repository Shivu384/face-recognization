import uuid
import logging
from datetime import datetime, timezone, timedelta

import bcrypt
import jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.models.user import User
from app.schemas.auth import TokenPayload

REDIS_BLACKLIST_PREFIX = "refresh_blacklist:"
ACCESS_TYPE = "access"
REFRESH_TYPE = "refresh"

_logger = logging.getLogger(__name__)

# In-memory fallback when Redis is unavailable
_memory_blacklist: set[str] = set()
_redis_available: bool | None = None  # None = not yet checked


def get_redis():
    global _redis_available
    try:
        from redis import Redis
        r = Redis.from_url(settings.redis_url, decode_responses=True, socket_connect_timeout=2)
        r.ping()
        _redis_available = True
        return r
    except Exception:
        if _redis_available is not False:
            _logger.warning("Redis unavailable — using in-memory token blacklist")
        _redis_available = False
        return None


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def create_access_token(user_id: int, role: str) -> str:
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": user_id,
        "role": role,
        "type": ACCESS_TYPE,
        "exp": expire,
        "iat": now,
    }
    return jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm="HS256",
    )


def create_refresh_token(user_id: int, role: str) -> tuple[str, str]:
    jti = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=settings.refresh_token_expire_days)
    payload = {
        "sub": user_id,
        "role": role,
        "type": REFRESH_TYPE,
        "jti": jti,
        "exp": expire,
        "iat": now,
    }
    token = jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm="HS256",
    )
    return token, jti


def decode_token(token: str) -> TokenPayload | None:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=["HS256"],
        )
        return TokenPayload(
            sub=payload["sub"],
            role=payload["role"],
            jti=payload.get("jti"),
            type=payload.get("type", "access"),
        )
    except jwt.PyJWTError:
        return None


def blacklist_refresh_token(jti: str) -> None:
    r = get_redis()
    if r is not None:
        expire_seconds = settings.refresh_token_expire_days * 24 * 60 * 60
        r.setex(REDIS_BLACKLIST_PREFIX + jti, expire_seconds, "1")
    else:
        _memory_blacklist.add(jti)


def is_refresh_blacklisted(jti: str) -> bool:
    r = get_redis()
    if r is not None:
        return r.exists(REDIS_BLACKLIST_PREFIX + jti) > 0
    return jti in _memory_blacklist


def register_user(db: Session, email: str, password: str, role: str = "student") -> User:
    if role not in ("admin", "teacher", "student"):
        role = "student"
    hashed = hash_password(password)
    user = User(email=email, hashed_password=hashed, role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def login_user(
    db: Session,
    email: str,
    password: str,
) -> tuple[User, str, str, str] | None:
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        return None
    access = create_access_token(user.id, user.role)
    refresh, jti = create_refresh_token(user.id, user.role)
    return user, access, refresh, jti


def refresh_tokens(
    db: Session,
    refresh_token: str,
) -> tuple[User, str, str, str] | None:
    payload = decode_token(refresh_token)
    if not payload or payload.type != REFRESH_TYPE or not payload.jti:
        return None
    if is_refresh_blacklisted(payload.jti):
        return None
    user = db.query(User).filter(User.id == payload.sub).first()
    if not user:
        return None
    blacklist_refresh_token(payload.jti)
    access = create_access_token(user.id, user.role)
    new_refresh, new_jti = create_refresh_token(user.id, user.role)
    return user, access, new_refresh, new_jti
