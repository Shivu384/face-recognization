import sqlalchemy as sa
from app.models.base import Base


class Class(Base):
    __tablename__ = "classes"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(255), nullable=False)
    description = sa.Column(sa.Text(), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    created_by_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )


class Enrollment(Base):
    __tablename__ = "enrollments"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    class_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("classes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    enrolled_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())

    __table_args__ = (
        sa.UniqueConstraint("class_id", "user_id", name="uq_class_user"),
    )
