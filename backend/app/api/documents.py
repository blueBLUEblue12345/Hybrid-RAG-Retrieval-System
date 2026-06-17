from fastapi import APIRouter, Depends, UploadFile, File, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.schemas import DocumentResponse, DocumentListResponse
from app.core.security import get_current_user
from app.core.database import get_db
from app.services.document_parser import parse_document, get_file_type
from app.repositories.document_repository import create_document, get_document_by_id, list_documents
from app.repositories.document_repository import delete_document as repo_delete_document
from app.services.chroma_service import chroma_service
from app.repositories.knowledge_repository import get_kb_docs_by_document_id
from app.exceptions import BadRequestError, NotFoundError
import secrets
import os
from app.core.config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE

router = APIRouter()

_MIME_MAP = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
    ".md": "text/markdown",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".csv": "text/csv",
}


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...), current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise BadRequestError(f"不支持的文件类型: {ext}")

    file_id = secrets.token_urlsafe(16)
    file_path = UPLOAD_DIR / f"{file_id}{ext}"

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise BadRequestError("文件大小超过限制")

    with open(file_path, "wb") as f:
        f.write(content)

    file_size = len(content)
    file_type = get_file_type(ext)

    try:
        doc = create_document(db, file_id, current_user["user_id"], file.filename, file_type, file_size, str(file_path))
        doc_content = parse_document(str(file_path), file_type)
        chunk_count = len(doc_content) if isinstance(doc_content, list) else 1
        content_text = "\n".join(doc_content) if isinstance(doc_content, list) else doc_content
        doc.content = content_text
        doc.chunk_count = chunk_count
        doc.status = "completed"
        db.commit()
    except Exception as e:
        doc.status = "failed"
        db.commit()
        raise BadRequestError(f"文档解析失败: {str(e)}")

    return DocumentResponse(
        id=file_id, filename=file.filename, file_type=file_type,
        file_size=file_size, status="completed", chunk_count=chunk_count, created_at="",
    )


@router.get("/", response_model=DocumentListResponse)
async def list_user_documents(skip: int = 0, limit: int = 20, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    docs, total = list_documents(db, current_user["user_id"], skip, limit)
    return DocumentListResponse(
        documents=[
            DocumentResponse(
                id=d.id, filename=d.filename, file_type=d.file_type,
                file_size=d.file_size, status=d.status,
                chunk_count=d.chunk_count,
                created_at=d.created_at.isoformat() if d.created_at else "",
            ) for d in docs
        ],
        total=total,
    )


@router.delete("/{doc_id}")
async def delete_document_endpoint(doc_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = get_document_by_id(db, doc_id, current_user["user_id"])
    if not doc:
        raise NotFoundError("文档不存在")
    kb_ids = get_kb_docs_by_document_id(db, doc_id)
    for kb_id in kb_ids:
        chroma_service.delete_document(kb_id, doc_id)
    try:
        os.remove(doc.file_path)
    except OSError:
        pass
    repo_delete_document(db, doc)
    return {"message": "文档已删除"}


@router.get("/{doc_id}/download")
async def download_document(doc_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = get_document_by_id(db, doc_id, current_user["user_id"])
    if not doc:
        raise NotFoundError("文档不存在")
    if not os.path.exists(doc.file_path):
        raise NotFoundError("文件不存在")
    ext = os.path.splitext(doc.file_path)[1].lower()
    media_type = _MIME_MAP.get(ext, "application/octet-stream")
    return FileResponse(
        path=doc.file_path,
        media_type=media_type,
        filename=doc.filename,
    )


@router.get("/{doc_id}/preview")
async def preview_document(doc_id: str, request: Request, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = get_document_by_id(db, doc_id, current_user["user_id"])
    if not doc:
        raise NotFoundError("文档不存在")
    if doc.file_type == "pdf":
        base_url = str(request.base_url).rstrip("/")
        return {"type": "pdf", "url": f"{base_url}/api/documents/{doc_id}/download"}
    elif doc.file_type in ("txt", "markdown", "csv"):
        try:
            with open(doc.file_path, "r", encoding="utf-8") as f:
                content = f.read()
            return {"type": "text", "content": content}
        except UnicodeDecodeError:
            with open(doc.file_path, "r", encoding="gbk") as f:
                content = f.read()
            return {"type": "text", "content": content}
    else:
        return {"type": "unsupported", "message": "该文件类型不支持在线预览，请下载后查看"}
