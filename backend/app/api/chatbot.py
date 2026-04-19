from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.chatbot_schema import (
    ChatBotResponse,
    ChatMessageRequest,
    ChatMessageResponse,
    ChatSessionResponse,
    ChatSessionWithMessages,
    FAQCreateRequest,
    FAQResponse,
    FAQUpdateRequest,
)
from app.services import chatbot_service

router = APIRouter(prefix="/chatbot", tags=["chatbot"])


# ---------------------------------------------------------------------------
# Chat interaction
# ---------------------------------------------------------------------------

@router.post("/message", response_model=ChatBotResponse)
def send_message(
    body: ChatMessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session, user_msg, bot_msg = chatbot_service.process_message(
        db, current_user, body.message, body.session_id,
    )
    return {
        "session_id": session.id,
        "user_message": ChatMessageResponse.model_validate(user_msg),
        "bot_response": ChatMessageResponse.model_validate(bot_msg),
    }


# ---------------------------------------------------------------------------
# Chat sessions
# ---------------------------------------------------------------------------

@router.get("/sessions", response_model=list[ChatSessionResponse])
def list_sessions(
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return chatbot_service.get_user_sessions(db, current_user.id, limit)


@router.get("/sessions/{session_id}", response_model=ChatSessionWithMessages)
def get_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    messages = chatbot_service.get_session_messages(db, session_id, current_user.id)
    from app.models.chat_session import ChatSession
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id,
    ).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return ChatSessionWithMessages(
        id=session.id,
        user_id=session.user_id,
        title=session.title,
        is_active=session.is_active,
        created_at=session.created_at,
        updated_at=session.updated_at,
        messages=[ChatMessageResponse.model_validate(m) for m in messages],
    )


@router.delete("/sessions/{session_id}")
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not chatbot_service.delete_session(db, session_id, current_user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return {"status": "deleted"}


# ---------------------------------------------------------------------------
# FAQ management (admin/teacher)
# ---------------------------------------------------------------------------

@router.post("/faqs", response_model=FAQResponse)
def create_faq(
    body: FAQCreateRequest,
    _: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    return chatbot_service.create_faq(db, body.question, body.answer, body.category, body.keywords)


@router.get("/faqs", response_model=list[FAQResponse])
def list_faqs(
    category: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return chatbot_service.get_faqs(db, category)


@router.put("/faqs/{faq_id}", response_model=FAQResponse)
def update_faq(
    faq_id: int,
    body: FAQUpdateRequest,
    _: User = Depends(require_role(["admin", "teacher"])),
    db: Session = Depends(get_db),
):
    result = chatbot_service.update_faq(
        db, faq_id,
        question=body.question, answer=body.answer,
        category=body.category, keywords=body.keywords,
        is_active=body.is_active,
    )
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FAQ not found")
    return result


@router.delete("/faqs/{faq_id}")
def delete_faq(
    faq_id: int,
    _: User = Depends(require_role(["admin"])),
    db: Session = Depends(get_db),
):
    if not chatbot_service.delete_faq(db, faq_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FAQ not found")
    return {"status": "deleted"}
