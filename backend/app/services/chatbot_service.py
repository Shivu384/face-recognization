import logging
import re
from datetime import datetime, timezone

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.chat_session import ChatSession, ChatMessage, ChatbotFAQ
from app.models.attendance_session import AttendanceSession, Attendance
from app.models.class_model import Class, Enrollment
from app.models.user import User

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Intent detection (keyword-based, no external NLP dependency needed)
# ---------------------------------------------------------------------------

INTENT_PATTERNS: dict[str, list[str]] = {
    "greeting": ["hello", "hi", "hey", "good morning", "good afternoon", "good evening", "greetings", "yo", "what's up"],
    "attendance_status": ["my attendance", "attendance record", "how many classes", "attendance percentage", "attendance rate", "present", "absent", "check attendance", "attendance summary", "attendance history"],
    "class_schedule": ["schedule", "class time", "upcoming class", "next class", "timetable", "when is class", "class schedule", "today's class", "tomorrow's class"],
    "session_info": ["current session", "active session", "today session", "running session", "session status", "live session", "ongoing session"],
    "help": ["help", "what can you do", "commands", "features", "options", "assist", "support", "guide"],
    "faq": ["faq", "question", "how to", "how do i", "what is", "why", "when", "where", "can i", "is there"],
    "report": ["report", "export", "download", "csv", "analytics", "statistics", "data", "insights"],
    "profile": ["my profile", "my info", "my details", "account", "settings", "personal info", "user account"],
    "goodbye": ["bye", "goodbye", "thanks", "thank you", "see you", "exit", "quit", "farewell"],
    "technical": ["camera", "browser", "permission", "error", "issue", "problem", "not working", "slow", "loading"],
    "face_recognition": ["face", "recognition", "scan", "photo", "image", "selfie", "face detection"],
    "attendance_marking": ["mark attendance", "check in", "present", "sign in", "log attendance", "register attendance"],
}


def detect_intent(message: str) -> str:
    lower = message.lower().strip()
    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if pattern in lower:
                return intent
    return "general"


# ---------------------------------------------------------------------------
# Response generation per intent
# ---------------------------------------------------------------------------

def _handle_greeting(user: User) -> str:
    return f"Hello{', ' + user.email.split('@')[0] if user else ''}! I'm the Attendance Assistant. How can I help you today?"


def _handle_help(user: User) -> str:
    return (
        "Here's what I can help you with:\n"
        "• **My attendance** — View your attendance summary\n"
        "• **Active session** — Check currently running sessions\n"
        "• **Schedule** — View upcoming classes\n"
        "• **Report** — Learn how to export reports\n"
        "• **My profile** — View your account info\n"
        "• **FAQ** — Browse frequently asked questions\n\n"
        "Just type your question and I'll do my best to help!"
    )


def _handle_attendance_status(db: Session, user: User) -> str:
    total_records = (
        db.query(func.count(Attendance.id))
        .filter(Attendance.user_id == user.id)
        .scalar()
    )
    total_sessions = db.query(func.count(AttendanceSession.id)).scalar()
    rate = round((total_records / total_sessions * 100), 1) if total_sessions else 0

    return (
        f"📊 **Your Attendance Summary**\n"
        f"• Sessions attended: **{total_records}**\n"
        f"• Total sessions: **{total_sessions}**\n"
        f"• Attendance rate: **{rate}%**\n\n"
        f"Visit the Analytics page for detailed trends."
    )


def _handle_session_info(db: Session) -> str:
    active_sessions = (
        db.query(AttendanceSession)
        .filter(AttendanceSession.ended_at.is_(None))
        .all()
    )
    if not active_sessions:
        return "There are no active sessions right now."

    lines = ["**Active Sessions:**"]
    for s in active_sessions:
        lines.append(f"• {s.name} (started at {s.started_at.strftime('%H:%M') if s.started_at else 'N/A'})")
    return "\n".join(lines)


def _handle_class_schedule(db: Session, user: User) -> str:
    enrollments = (
        db.query(Enrollment)
        .filter(Enrollment.user_id == user.id)
        .all()
    )
    if not enrollments:
        return "You are not enrolled in any classes yet. Contact your administrator to get enrolled."

    class_ids = [e.class_id for e in enrollments]
    classes = db.query(Class).filter(Class.id.in_(class_ids)).all()
    lines = ["**Your Enrolled Classes:**"]
    for c in classes:
        lines.append(f"• {c.name}")
    lines.append("\nContact your teacher for specific session timings.")
    return "\n".join(lines)


def _handle_report(user: User) -> str:
    if user.role in ("admin", "teacher"):
        return (
            "You can generate and export attendance reports from the **Reports** page.\n"
            "• Filter by date range, class, or student\n"
            "• Export as CSV for further analysis"
        )
    return "Your attendance records can be viewed on the **Dashboard**. Ask your administrator for detailed reports."


def _handle_profile(user: User) -> str:
    return (
        f"**Your Profile**\n"
        f"• Email: {user.email}\n"
        f"• Role: {user.role.capitalize()}\n"
        f"• Member since: {user.created_at.strftime('%B %d, %Y') if user.created_at else 'N/A'}"
    )


def _handle_goodbye(user: User) -> str:
    return f"Goodbye{', ' + user.email.split('@')[0] if user else ''}! Have a great day! 👋"


def _handle_faq(db: Session, message: str) -> str:
    faqs = db.query(ChatbotFAQ).filter(ChatbotFAQ.is_active.is_(True)).all()
    if not faqs:
        return "No FAQs are available at the moment. Please contact your administrator for help."

    lower = message.lower()
    best_match: ChatbotFAQ | None = None
    best_score = 0

    for faq in faqs:
        score = 0
        keywords = (faq.keywords or "").lower().split(",")
        for kw in keywords:
            kw = kw.strip()
            if kw and kw in lower:
                score += 1
        q_words = faq.question.lower().split()
        for w in q_words:
            if w in lower and len(w) > 3:
                score += 1
        if score > best_score:
            best_score = score
            best_match = faq

    if best_match and best_score > 0:
        return f"**Q: {best_match.question}**\n\n{best_match.answer}"

    lines = ["Here are some frequently asked questions:\n"]
    for faq in faqs[:5]:
        lines.append(f"• {faq.question}")
    lines.append("\nType your specific question for a more targeted answer.")
    return "\n".join(lines)


def _handle_technical(db: Session, message: str) -> str:
    faq_response = _handle_faq(db, message)
    if "frequently asked questions" not in faq_response.lower():
        return faq_response
    return (
        "For technical support, here are common solutions:\n"
        "· **Camera issues** - Check permissions and browser settings\n"
        "· **Slow performance** - Clear cache and check internet\n"
        "· **Login problems** - Contact your administrator\n\n"
        "Describe your specific issue for targeted help."
    )


def _handle_face_recognition(db: Session, message: str) -> str:
    faq_response = _handle_faq(db, message)
    if "frequently asked questions" not in faq_response.lower():
        return faq_response
    return (
        "Regarding face recognition:\n"
        "· **How it works** - Uses secure facial identification\n"
        "· **Privacy** - Data is encrypted and secure\n"
        "· **Troubleshooting** - Ensure good lighting and clear view\n\n"
        "Ask specific questions for detailed answers."
    )


def _handle_attendance_marking(db: Session, message: str) -> str:
    faq_response = _handle_faq(db, message)
    if "frequently asked questions" not in faq_response.lower():
        return faq_response
    return (
        "For attendance marking:\n"
        "· **Method** - Use face recognition at the attendance page\n"
        "· **Frequency** - Once every 30 minutes per session\n"
        "· **Issues** - Contact admin if face not recognized\n\n"
        "Ask about specific problems for help."
    )


def _handle_general(db: Session, message: str) -> str:
    faq_response = _handle_faq(db, message)
    if "frequently asked questions" not in faq_response.lower():
        return faq_response
    return (
        "I'm not sure I understand. Here are some things you can ask me:\n"
        "· **My attendance** - Check your attendance\n"
        "· **Active session** - See running sessions\n"
        "· **Help** - See all available commands\n"
        "· **Technical issues** - Camera, browser, permission problems\n"
        "· **Face recognition** - How it works and troubleshooting\n\n"
        "Or just describe what you need and I'll try to help!"
    )


def generate_response(db: Session, user: User, message: str, intent: str) -> str:
    handlers = {
        "greeting": lambda: _handle_greeting(user),
        "help": lambda: _handle_help(user),
        "attendance_status": lambda: _handle_attendance_status(db, user),
        "session_info": lambda: _handle_session_info(db),
        "class_schedule": lambda: _handle_class_schedule(db, user),
        "report": lambda: _handle_report(user),
        "profile": lambda: _handle_profile(user),
        "goodbye": lambda: _handle_goodbye(user),
        "faq": lambda: _handle_faq(db, message),
        "technical": lambda: _handle_technical(db, message),
        "face_recognition": lambda: _handle_face_recognition(db, message),
        "attendance_marking": lambda: _handle_attendance_marking(db, message),
        "general": lambda: _handle_general(db, message),
    }
    handler = handlers.get(intent, handlers["general"])
    return handler()


# ---------------------------------------------------------------------------
# Session & message management
# ---------------------------------------------------------------------------

def get_or_create_session(db: Session, user_id: int, session_id: int | None = None) -> ChatSession:
    if session_id:
        existing = db.query(ChatSession).filter(
            ChatSession.id == session_id,
            ChatSession.user_id == user_id,
        ).first()
        if existing:
            return existing

    session = ChatSession(user_id=user_id, title="New conversation")
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def save_message(db: Session, session_id: int, role: str, content: str, intent: str | None = None) -> ChatMessage:
    msg = ChatMessage(
        session_id=session_id,
        role=role,
        content=content,
        intent=intent,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def process_message(db: Session, user: User, message: str, session_id: int | None = None) -> tuple[ChatSession, ChatMessage, ChatMessage]:
    session = get_or_create_session(db, user.id, session_id)

    if session.title == "New conversation":
        session.title = message[:80]
        db.commit()

    intent = detect_intent(message)

    user_msg = save_message(db, session.id, "user", message, intent)

    response_text = generate_response(db, user, message, intent)
    bot_msg = save_message(db, session.id, "assistant", response_text, intent)

    return session, user_msg, bot_msg


def get_user_sessions(db: Session, user_id: int, limit: int = 20) -> list[ChatSession]:
    return (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user_id)
        .order_by(ChatSession.updated_at.desc())
        .limit(limit)
        .all()
    )


def get_session_messages(db: Session, session_id: int, user_id: int) -> list[ChatMessage]:
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id,
    ).first()
    if not session:
        return []
    return (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )


def delete_session(db: Session, session_id: int, user_id: int) -> bool:
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id,
    ).first()
    if not session:
        return False
    db.delete(session)
    db.commit()
    return True


# ---------------------------------------------------------------------------
# FAQ CRUD
# ---------------------------------------------------------------------------

def create_faq(db: Session, question: str, answer: str, category: str | None = None, keywords: str | None = None) -> ChatbotFAQ:
    faq = ChatbotFAQ(question=question, answer=answer, category=category, keywords=keywords)
    db.add(faq)
    db.commit()
    db.refresh(faq)
    return faq


def get_faqs(db: Session, category: str | None = None, active_only: bool = True) -> list[ChatbotFAQ]:
    q = db.query(ChatbotFAQ)
    if active_only:
        q = q.filter(ChatbotFAQ.is_active.is_(True))
    if category:
        q = q.filter(ChatbotFAQ.category == category)
    return q.order_by(ChatbotFAQ.created_at.desc()).all()


def update_faq(db: Session, faq_id: int, **kwargs) -> ChatbotFAQ | None:
    faq = db.query(ChatbotFAQ).filter(ChatbotFAQ.id == faq_id).first()
    if not faq:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(faq, key):
            setattr(faq, key, value)
    db.commit()
    db.refresh(faq)
    return faq


def delete_faq(db: Session, faq_id: int) -> bool:
    faq = db.query(ChatbotFAQ).filter(ChatbotFAQ.id == faq_id).first()
    if not faq:
        return False
    db.delete(faq)
    db.commit()
    return True
