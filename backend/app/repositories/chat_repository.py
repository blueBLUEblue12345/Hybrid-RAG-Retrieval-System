from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.models import ChatSession, ChatMessage


def create_session(db: Session, session_id: str, user_id: str, title: str) -> ChatSession:
    session = ChatSession(id=session_id, user_id=user_id, title=title)
    db.add(session)
    db.commit()
    return session


def get_session_by_id(db: Session, session_id: str, user_id: str) -> Optional[ChatSession]:
    return db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user_id).first()


def list_sessions(db: Session, user_id: str) -> List[ChatSession]:
    return db.query(ChatSession).filter(ChatSession.user_id == user_id).order_by(ChatSession.updated_at.desc()).all()


def delete_session(db: Session, session: ChatSession):
    db.query(ChatMessage).filter(ChatMessage.session_id == session.id).delete()
    db.delete(session)
    db.commit()


def create_message(db: Session, session_id: str, role: str, content: str, sources: Optional[list] = None) -> ChatMessage:
    msg = ChatMessage(session_id=session_id, role=role, content=content, sources=sources)
    db.add(msg)
    db.commit()
    return msg


def get_messages_by_session(db: Session, session_id: str) -> List[ChatMessage]:
    return db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at.asc()).all()


def delete_all_sessions(db: Session, user_id: str):
    session_ids = [s.id for s in db.query(ChatSession).filter(ChatSession.user_id == user_id).all()]
    if session_ids:
        db.query(ChatMessage).filter(ChatMessage.session_id.in_(session_ids)).delete(synchronize_session=False)
        db.query(ChatSession).filter(ChatSession.user_id == user_id).delete()
    db.commit()


def update_session_timestamp(db: Session, session_id: str):
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if session:
        session.updated_at = datetime.utcnow()
        db.commit()
