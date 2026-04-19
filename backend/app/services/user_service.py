from sqlalchemy.orm import Session

from app.models.user import User
from app.services.auth_service import get_user_by_email, hash_password


def list_users(
    db: Session,
    role: str | None = None,
    search: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[User]:
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    if search:
        q = q.filter(User.email.ilike("%" + search + "%"))
    return q.order_by(User.created_at.desc()).offset(offset).limit(limit).all()


def get_user(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, email: str, password: str, role: str = "student") -> User:
    if get_user_by_email(db, email):
        raise ValueError("Email already registered")
    if role not in ("admin", "teacher", "student"):
        role = "student"
    user = User(email=email, hashed_password=hash_password(password), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(
    db: Session,
    user_id: int,
    email: str | None = None,
    password: str | None = None,
    role: str | None = None,
) -> User | None:
    user = get_user(db, user_id)
    if not user:
        return None
    if email is not None:
        if email != user.email and get_user_by_email(db, email):
            raise ValueError("Email already in use")
        user.email = email
    if password is not None:
        user.hashed_password = hash_password(password)
    if role is not None and role in ("admin", "teacher", "student"):
        user.role = role
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user_id: int) -> bool:
    user = get_user(db, user_id)
    if not user:
        return False
    db.delete(user)
    db.commit()
    return True
