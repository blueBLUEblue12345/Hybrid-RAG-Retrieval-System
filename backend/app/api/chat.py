from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.schemas import ChatMessageRequest, ChatSessionResponse, ChatMessageResponse
from app.core.security import get_current_user
from app.core.database import get_db
from app.repositories.chat_repository import create_session, get_session_by_id, list_sessions, delete_session, delete_all_sessions, create_message, get_messages_by_session, update_session_timestamp
from app.services.rag_pipeline import generate_rag_response
from app.exceptions import NotFoundError
import secrets
import json

router = APIRouter()


@router.post("/message")
async def send_message(req: ChatMessageRequest, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    user_id = current_user["user_id"]

    session_id = req.session_id
    if not session_id:
        session_id = secrets.token_urlsafe(16)
        title = req.message[:30] + ("..." if len(req.message) > 30 else "")
        create_session(db, session_id, user_id, title)

    create_message(db, session_id, "user", req.message)

    async def event_stream():
        try:
            async for event in generate_rag_response(query=req.message, user_id=user_id, kb_id=req.kb_id, session_id=session_id, db=db, deep_thinking=req.deep_thinking):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/sessions", response_model=list[ChatSessionResponse])
async def list_user_sessions(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = list_sessions(db, current_user["user_id"])
    return [
        ChatSessionResponse(
            id=s.id, user_id=s.user_id, title=s.title,
            created_at=s.created_at.isoformat() if s.created_at else "",
            updated_at=s.updated_at.isoformat() if s.updated_at else "",
        ) for s in sessions
    ]


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageResponse])
async def get_session_messages(session_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    session = get_session_by_id(db, session_id, current_user["user_id"])
    if not session:
        raise NotFoundError("会话不存在")
    messages = get_messages_by_session(db, session_id)
    return [
        ChatMessageResponse(
            id=m.id, role=m.role, content=m.content,
            sources=m.sources or [],
            created_at=m.created_at.isoformat() if m.created_at else "",
        ) for m in messages
    ]


@router.delete("/sessions/{session_id}")
async def delete_user_session(session_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    session = get_session_by_id(db, session_id, current_user["user_id"])
    if not session:
        raise NotFoundError("会话不存在")
    delete_session(db, session)
    return {"message": "会话已删除"}


@router.delete("/sessions")
async def delete_all_user_sessions(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    delete_all_sessions(db, current_user["user_id"])
    return {"message": "所有会话已清除"}
