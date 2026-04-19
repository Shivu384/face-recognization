import sqlalchemy as sa
from app.models.base import Base


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title = sa.Column(sa.String(255), nullable=True)
    is_active = sa.Column(sa.Boolean, default=True)
    created_at = sa.Column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )
    updated_at = sa.Column(
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    )


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    session_id = sa.Column(
        sa.Integer,
        sa.ForeignKey("chat_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role = sa.Column(sa.String(20), nullable=False)
    content = sa.Column(sa.Text, nullable=False)
    intent = sa.Column(sa.String(100), nullable=True)
    created_at = sa.Column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )


class ChatbotFAQ(Base):
    __tablename__ = "chatbot_faqs"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    question = sa.Column(sa.Text, nullable=False)
    answer = sa.Column(sa.Text, nullable=False)
    category = sa.Column(sa.String(100), nullable=True, index=True)
    keywords = sa.Column(sa.Text, nullable=True)
    is_active = sa.Column(sa.Boolean, default=True)
    created_at = sa.Column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )
