from datetime import datetime
from pydantic import BaseModel


class ChatMessageRequest(BaseModel):
    message: str
    session_id: int | None = None


class ChatMessageResponse(BaseModel):
    id: int
    session_id: int
    role: str
    content: str
    intent: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class ChatSessionResponse(BaseModel):
    id: int
    user_id: int
    title: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True


class ChatSessionWithMessages(ChatSessionResponse):
    messages: list[ChatMessageResponse] = []


class ChatBotResponse(BaseModel):
    session_id: int
    user_message: ChatMessageResponse
    bot_response: ChatMessageResponse


class FAQCreateRequest(BaseModel):
    question: str
    answer: str
    category: str | None = None
    keywords: str | None = None


class FAQUpdateRequest(BaseModel):
    question: str | None = None
    answer: str | None = None
    category: str | None = None
    keywords: str | None = None
    is_active: bool | None = None


class FAQResponse(BaseModel):
    id: int
    question: str
    answer: str
    category: str | None
    keywords: str | None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
