from sqlalchemy.orm import Session

from app.models.class_model import Class, Enrollment
from app.models.user import User


def list_classes(db: Session, limit: int = 100, offset: int = 0) -> list[Class]:
    return (
        db.query(Class)
        .order_by(Class.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def get_class(db: Session, class_id: int) -> Class | None:
    return db.query(Class).filter(Class.id == class_id).first()


def create_class(
    db: Session,
    name: str,
    description: str | None = None,
    created_by_id: int | None = None,
) -> Class:
    c = Class(name=name, description=description, created_by_id=created_by_id)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


def update_class(
    db: Session,
    class_id: int,
    name: str | None = None,
    description: str | None = None,
) -> Class | None:
    c = get_class(db, class_id)
    if not c:
        return None
    if name is not None:
        c.name = name
    if description is not None:
        c.description = description
    db.commit()
    db.refresh(c)
    return c


def delete_class(db: Session, class_id: int) -> bool:
    c = get_class(db, class_id)
    if not c:
        return False
    db.delete(c)
    db.commit()
    return True


def list_enrollments(db: Session, class_id: int) -> list[tuple[Enrollment, User]]:
    rows = (
        db.query(Enrollment, User)
        .join(User, Enrollment.user_id == User.id)
        .filter(Enrollment.class_id == class_id)
        .order_by(Enrollment.enrolled_at.desc())
        .all()
    )
    return [(e, u) for e, u in rows]


def add_enrollment(db: Session, class_id: int, user_id: int) -> Enrollment | None:
    if get_class(db, class_id) is None:
        return None
    existing = (
        db.query(Enrollment)
        .filter(Enrollment.class_id == class_id, Enrollment.user_id == user_id)
        .first()
    )
    if existing:
        return existing
    e = Enrollment(class_id=class_id, user_id=user_id)
    db.add(e)
    db.commit()
    db.refresh(e)
    return e


def add_enrollments_bulk(db: Session, class_id: int, user_ids: list[int]) -> list[Enrollment]:
    added = []
    for uid in user_ids:
        e = add_enrollment(db, class_id, uid)
        if e:
            added.append(e)
    return added


def remove_enrollment(db: Session, class_id: int, user_id: int) -> bool:
    e = (
        db.query(Enrollment)
        .filter(Enrollment.class_id == class_id, Enrollment.user_id == user_id)
        .first()
    )
    if not e:
        return False
    db.delete(e)
    db.commit()
    return True
