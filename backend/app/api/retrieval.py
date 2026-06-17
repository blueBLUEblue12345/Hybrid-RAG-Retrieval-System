import time
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas import RetrievalRequest, RetrievalResponse, RetrievalResult
from app.core.security import get_current_user
from app.core.database import get_db
from app.repositories.document_repository import get_documents_by_user_id
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.vector_retriever import VectorRetriever
from app.retrieval.keyword_retriever import KeywordRetriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.services.document_parser import _chunk_text
from app.core.config import FINAL_TOP_K

router = APIRouter()

_bm25 = BM25Retriever()
_vector = VectorRetriever()
_keyword = KeywordRetriever()
_hybrid = HybridRetriever(_bm25, _vector, _keyword)
_bm25_indexes: dict = {}


def _build_chunks(documents) -> list:
    chunks = []
    for d in documents:
        content = d.content or ""
        doc_id = d.id
        filename = d.filename
        user_id = d.user_id
        text_chunks = _chunk_text(content)
        for idx, chunk_text in enumerate(text_chunks):
            chunk_id = f"{doc_id}_{idx}"
            chunks.append({
                "id": chunk_id,
                "doc_id": doc_id,
                "content": chunk_text,
                "filename": filename,
                "user_id": user_id,
            })
    return chunks


@router.post("/search", response_model=RetrievalResponse)
async def retrieval_search(
    req: RetrievalRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = current_user["user_id"]
    documents = get_documents_by_user_id(db, user_id)

    if not documents:
        return RetrievalResponse(
            results=[],
            query=req.query,
            retrieval_time_ms=0.0,
        )

    chunks = _build_chunks(documents)
    chunk_count = len(chunks)

    if _bm25_indexes.get(user_id) != chunk_count:
        _bm25.build_index(chunks)
        _bm25_indexes[user_id] = chunk_count

    top_k = min(req.top_k, FINAL_TOP_K)

    start = time.perf_counter()
    raw_results = await _hybrid.search(req.query, chunks, user_id, kb_id=req.kb_id, final_top_k=top_k)
    elapsed = (time.perf_counter() - start) * 1000

    results = [
        RetrievalResult(
            doc_id=r["doc_id"],
            score=r["rrf_score"],
            content=r["content"],
            source=r["source"],
            bm25_score=r.get("bm25_score"),
            vector_score=r.get("vector_score"),
            keyword_score=r.get("keyword_score"),
        )
        for r in raw_results
    ]

    return RetrievalResponse(
        results=results,
        query=req.query,
        retrieval_time_ms=round(elapsed, 2),
    )
