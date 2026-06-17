import json
from typing import AsyncGenerator, Optional, Dict
from sqlalchemy.orm import Session
from app.repositories.document_repository import get_documents_by_user_id
from app.repositories.chat_repository import create_message, update_session_timestamp
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.vector_retriever import VectorRetriever
from app.retrieval.keyword_retriever import KeywordRetriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.services.llm_service import llm_service
from app.services.document_parser import _chunk_text

_bm25 = BM25Retriever()
_vector = VectorRetriever()
_keyword = KeywordRetriever()
_hybrid = HybridRetriever(_bm25, _vector, _keyword)

_bm25_indexes: Dict[str, int] = {}


def _build_chunks(documents) -> list:
    """Flatten documents into chunks using the same chunking logic as ChromaDB."""
    chunks = []
    for d in documents:
        content = d.content or ""
        doc_id = d.id
        filename = d.filename
        user_id = d.user_id
        # Use _chunk_text to match ChromaDB chunking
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


async def generate_rag_response(
    query: str,
    user_id: str,
    kb_id: Optional[str] = None,
    session_id: Optional[str] = None,
    db: Optional[Session] = None,
    deep_thinking: bool = False,
) -> AsyncGenerator[dict, None]:
    documents = get_documents_by_user_id(db, user_id) if db else []

    sources = []
    context = ""

    if documents:
        chunks = _build_chunks(documents)
        chunk_count = len(chunks)
        if _bm25_indexes.get(user_id) != chunk_count:
            _bm25.build_index(chunks)
            _bm25_indexes[user_id] = chunk_count

        retrieval_results = await _hybrid.search(query, chunks, user_id, kb_id=kb_id)
        sources = list({r["source"] for r in retrieval_results})
        context = "\n\n".join(r["content"] for r in retrieval_results)

    if context:
        if deep_thinking:
            system_prompt = (
                "你是一个深度思考型智能助手，拥有广泛的知识储备。回答时请优先参考以下资料，"
                "但也可以结合自身知识进行补充和扩展。\n\n"
                f"参考资料：\n{context}\n\n"
                "请按照以下步骤进行深度分析：\n"
                "1. 首先理解问题的核心和潜在意图\n"
                "2. 分析参考资料中的关键信息，识别不同观点和证据\n"
                "3. 从多个角度进行推理和分析，考虑各种可能性\n"
                "4. 综合以上分析，给出全面、深入的结论\n\n"
                "保持回答逻辑清晰、论证充分。如果参考资料与你的知识有冲突，以参考资料为准。"
            )
        else:
            system_prompt = (
                "你是一个智能助手，拥有广泛的知识储备。回答时请优先参考以下资料，"
                "但也可以结合自身知识进行补充和扩展。\n\n"
                f"参考资料：\n{context}\n\n"
                "请综合参考资料和你的知识来回答用户问题，保持回答准确、简洁。"
                "如果参考资料与你的知识有冲突，以参考资料为准。"
            )
    else:
        if deep_thinking:
            system_prompt = (
                "你是一个深度思考型智能助手，拥有广泛的知识储备。\n\n"
                "请按照以下步骤进行深度分析：\n"
                "1. 首先理解问题的核心和潜在意图\n"
                "2. 从多个角度进行推理和分析，考虑各种可能性\n"
                "3. 结合相关知识和经验进行论证\n"
                "4. 综合以上分析，给出全面、深入的结论\n\n"
                "保持回答逻辑清晰、论证充分。"
            )
        else:
            system_prompt = (
                "你是一个智能助手，拥有广泛的知识储备。"
                "请利用你的知识直接回答用户问题，保持回答准确、简洁。"
            )

    yield {"type": "start", "content": ""}

    full_response = ""
    try:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ]
        async for content in llm_service.chat_stream(messages):
            full_response += content
            yield {"type": "chunk", "content": content}
    except Exception as e:
        yield {"type": "error", "content": f"LLM调用失败: {str(e)}"}
        return

    yield {"type": "end", "content": "", "sources": sources}

    if session_id and db:
        create_message(db, session_id, "assistant", full_response, sources)
        update_session_timestamp(db, session_id)
