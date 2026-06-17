from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.models import Document


def create_document(db: Session, doc_id: str, user_id: str, filename: str, file_type: str, file_size: int, file_path: str) -> Document:
    doc = Document(
        id=doc_id, user_id=user_id, filename=filename, file_type=file_type,
        file_size=file_size, file_path=str(file_path), status="processing",
    )
    db.add(doc)
    db.commit()
    return doc


def get_document_by_id(db: Session, doc_id: str, user_id: str) -> Optional[Document]:
    return db.query(Document).filter(Document.id == doc_id, Document.user_id == user_id).first()


def list_documents(db: Session, user_id: str, skip: int = 0, limit: int = 20) -> tuple[List[Document], int]:
    query = db.query(Document).filter(Document.user_id == user_id)
    total = query.count()
    docs = query.order_by(Document.created_at.desc()).offset(skip).limit(limit).all()
    return docs, total


def delete_document(db: Session, doc: Document):
    db.delete(doc)
    db.commit()


def get_documents_by_user_id(db: Session, user_id: str) -> List[Document]:
    return db.query(Document).filter(
        Document.user_id == user_id,
        Document.status == "completed",
        Document.content.isnot(None),
    ).all()
