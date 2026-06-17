from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.models import KnowledgeBase, KBDocument, Document


def create_kb(db: Session, kb_id: str, user_id: str, name: str, description: Optional[str]) -> KnowledgeBase:
    kb = KnowledgeBase(id=kb_id, user_id=user_id, name=name, description=description)
    db.add(kb)
    db.commit()
    db.refresh(kb)
    return kb


def get_kb_by_id(db: Session, kb_id: str, user_id: str) -> Optional[KnowledgeBase]:
    return db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id, KnowledgeBase.user_id == user_id).first()


def list_kbs(db: Session, user_id: str) -> List[KnowledgeBase]:
    return db.query(KnowledgeBase).filter(KnowledgeBase.user_id == user_id).order_by(KnowledgeBase.created_at.desc()).all()


def delete_kb(db: Session, kb: KnowledgeBase):
    db.query(KBDocument).filter(KBDocument.kb_id == kb.id).delete()
    db.delete(kb)
    db.commit()


def add_document_to_kb(db: Session, kb_id: str, document_id: str):
    existing = db.query(KBDocument).filter(
        KBDocument.kb_id == kb_id,
        KBDocument.document_id == document_id
    ).first()
    if existing:
        return False
    kb_doc = KBDocument(kb_id=kb_id, document_id=document_id)
    db.add(kb_doc)
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if kb:
        kb.document_count = (kb.document_count or 0) + 1
    db.commit()
    return True


def get_kb_docs_by_document_id(db: Session, document_id: str) -> List[str]:
    kb_docs = db.query(KBDocument).filter(KBDocument.document_id == document_id).all()
    return [kb_doc.kb_id for kb_doc in kb_docs]


def get_kb_documents(db: Session, kb_id: str, user_id: str) -> List[Document]:
    kb_doc_ids = db.query(KBDocument.document_id).filter(KBDocument.kb_id == kb_id).all()
    kb_doc_ids = [d[0] for d in kb_doc_ids]
    if not kb_doc_ids:
        return []
    return db.query(Document).filter(Document.id.in_(kb_doc_ids)).order_by(Document.created_at.desc()).all()
