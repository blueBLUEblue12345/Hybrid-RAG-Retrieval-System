from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas import KBCreateRequest, KBResponse, KBListResponse, KBDocListResponse, DocumentResponse
from app.core.security import get_current_user
from app.core.database import get_db
from app.repositories.knowledge_repository import create_kb, get_kb_by_id, list_kbs, delete_kb, add_document_to_kb, get_kb_documents
from app.repositories.document_repository import get_document_by_id
from app.services.chroma_service import chroma_service
from app.models.models import KBDocument
from app.exceptions import NotFoundError, ConflictError
import secrets

router = APIRouter()


@router.post("/", response_model=KBResponse)
async def create_knowledge_base(req: KBCreateRequest, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    kb_id = secrets.token_urlsafe(16)
    kb = create_kb(db, kb_id, current_user["user_id"], req.name, req.description)
    return KBResponse(
        id=kb.id, user_id=kb.user_id, name=kb.name, description=kb.description,
        document_count=kb.document_count,
        created_at=kb.created_at.isoformat() if kb.created_at else "",
        updated_at=kb.updated_at.isoformat() if kb.updated_at else "",
    )


@router.get("/", response_model=KBListResponse)
async def list_knowledge_bases(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    kbs = list_kbs(db, current_user["user_id"])
    return KBListResponse(
        knowledge_bases=[
            KBResponse(
                id=kb.id, user_id=kb.user_id, name=kb.name, description=kb.description,
                document_count=kb.document_count,
                created_at=kb.created_at.isoformat() if kb.created_at else "",
                updated_at=kb.updated_at.isoformat() if kb.updated_at else "",
            ) for kb in kbs
        ],
        total=len(kbs),
    )


@router.get("/{kb_id}", response_model=KBResponse)
async def get_knowledge_base(kb_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    kb = get_kb_by_id(db, kb_id, current_user["user_id"])
    if not kb:
        raise NotFoundError("知识库不存在")
    return KBResponse(
        id=kb.id, user_id=kb.user_id, name=kb.name, description=kb.description,
        document_count=kb.document_count,
        created_at=kb.created_at.isoformat() if kb.created_at else "",
        updated_at=kb.updated_at.isoformat() if kb.updated_at else "",
    )


@router.delete("/{kb_id}")
async def delete_knowledge_base(kb_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    kb = get_kb_by_id(db, kb_id, current_user["user_id"])
    if not kb:
        raise NotFoundError("知识库不存在")
    chroma_service.delete_collection(kb_id)
    delete_kb(db, kb)
    return {"message": "知识库已删除"}


@router.get("/{kb_id}/documents", response_model=KBDocListResponse)
async def list_kb_documents(kb_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    kb = get_kb_by_id(db, kb_id, current_user["user_id"])
    if not kb:
        raise NotFoundError("知识库不存在")
    docs = get_kb_documents(db, kb_id, current_user["user_id"])
    return KBDocListResponse(
        documents=[
            DocumentResponse(
                id=d.id, filename=d.filename, file_type=d.file_type, file_size=d.file_size,
                status=d.status, chunk_count=d.chunk_count,
                created_at=d.created_at.isoformat() if d.created_at else "",
            ) for d in docs
        ],
        total=len(docs),
    )


@router.post("/{kb_id}/documents/{doc_id}")
async def add_document(kb_id: str, doc_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    kb = get_kb_by_id(db, kb_id, current_user["user_id"])
    if not kb:
        raise NotFoundError("知识库不存在")
    doc = get_document_by_id(db, doc_id, current_user["user_id"])
    if not doc:
        raise NotFoundError("文档不存在")
    success = add_document_to_kb(db, kb_id, doc_id)
    if not success:
        raise ConflictError("文档已在知识库中")

    if doc.content:
        from app.core.config import CHUNK_SIZE, CHUNK_OVERLAP
        text = doc.content
        chunks = []
        start = 0
        while start < len(text):
            end = start + CHUNK_SIZE
            chunk = text[start:end]
            if chunk.strip():
                chunks.append(chunk.strip())
            start = end - CHUNK_OVERLAP if end < len(text) else end
        if chunks:
            await chroma_service.add_documents(
                kb_id=kb_id,
                doc_id=doc_id,
                chunks=chunks,
                user_id=current_user["user_id"],
                filename=doc.filename,
            )

    return {"message": "文档已添加到知识库"}


@router.delete("/{kb_id}/documents/{doc_id}")
async def remove_document(kb_id: str, doc_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    kb = get_kb_by_id(db, kb_id, current_user["user_id"])
    if not kb:
        raise NotFoundError("知识库不存在")
    doc = get_document_by_id(db, doc_id, current_user["user_id"])
    if not doc:
        raise NotFoundError("文档不存在")

    chroma_service.delete_document(kb_id, doc_id)

    kb_doc = db.query(KBDocument).filter(KBDocument.kb_id == kb_id, KBDocument.document_id == doc_id).first()
    if kb_doc:
        db.delete(kb_doc)
        kb.document_count = db.query(KBDocument).filter(KBDocument.kb_id == kb_id).count()
        db.commit()

    return {"message": "文档已从知识库移除"}
