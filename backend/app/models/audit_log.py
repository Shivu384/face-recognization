import sqlalchemy as sa
from app.models.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    action = sa.Column(sa.String(100), nullable=False, index=True)
    resource_type = sa.Column(sa.String(50), nullable=True)
    resource_id = sa.Column(sa.Integer, nullable=True)
    details = sa.Column(sa.Text, nullable=True)
    ip_address = sa.Column(sa.String(45), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now(), index=True)
