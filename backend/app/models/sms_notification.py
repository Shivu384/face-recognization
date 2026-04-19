import sqlalchemy as sa
from app.models.base import Base


class SMSTemplate(Base):
    __tablename__ = "sms_templates"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(100), unique=True, nullable=False)
    body = sa.Column(sa.Text, nullable=False)
    category = sa.Column(
        sa.String(50), nullable=False, default="general", index=True
    )
    created_at = sa.Column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )
    updated_at = sa.Column(
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    )


class SMSNotification(Base):
    __tablename__ = "sms_notifications"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    phone_number = sa.Column(sa.String(20), nullable=False)
    message = sa.Column(sa.Text, nullable=False)
    template_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("sms_templates.id", ondelete="SET NULL"),
        nullable=True,
    )
    status = sa.Column(
        sa.String(20), nullable=False, default="pending", index=True
    )
    category = sa.Column(
        sa.String(50), nullable=False, default="general", index=True
    )
    provider_message_id = sa.Column(sa.String(255), nullable=True)
    error_message = sa.Column(sa.Text, nullable=True)
    sent_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    created_at = sa.Column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )


class SMSPreference(Base):
    __tablename__ = "sms_preferences"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    phone_number = sa.Column(sa.String(20), nullable=True)
    attendance_alerts = sa.Column(sa.Boolean, default=True)
    session_reminders = sa.Column(sa.Boolean, default=True)
    absentee_alerts = sa.Column(sa.Boolean, default=False)
    enabled = sa.Column(sa.Boolean, default=True)
    updated_at = sa.Column(
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    )
