from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from app.core.config import RRF_K, RRF_WEIGHTS, FINAL_TOP_K
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.vector_retriever import VectorRetriever
from app.retrieval.keyword_retriever import KeywordRetriever


class HybridRetriever:
    def __init__(
        self,
        bm25_retriever: BM25Retriever,
        vector_retriever: VectorRetriever,
        keyword_retriever: KeywordRetriever,
        rrf_k: int = RRF_K,
        weights: Dict[str, float] = None,
        final_top_k: int = FINAL_TOP_K,
    ):
        self.bm25 = bm25_retriever
        self.vector = vector_retriever
        self.keyword = keyword_retriever
        self.rrf_k = rrf_k
        self.weights = weights or RRF_WEIGHTS
        self.final_top_k = final_top_k

    async def search(self, query: str, chunks: List[Dict], user_id: str, kb_id: Optional[str] = None, final_top_k: Optional[int] = None) -> List[Dict]:
        """
        All three retrievers operate at chunk level.
        Each chunk must have: id, content, doc_id, filename, user_id
        """
        import asyncio

        bm25_results = self.bm25.search(query, top_k=20)
        vector_results, keyword_results = await asyncio.gather(
            self.vector.search(query, chunks, user_id, top_k=20, kb_id=kb_id),
            asyncio.to_thread(self.keyword.search, query, chunks),
        )

        rrf_scores: Dict[str, float] = defaultdict(float)
        score_details: Dict[str, Dict] = defaultdict(dict)

        for rank, (chunk_id, score) in enumerate(bm25_results, 1):
            rrf_scores[chunk_id] += self.weights["bm25"] / (self.rrf_k + rank)
            score_details[chunk_id]["bm25_score"] = score

        for rank, (chunk_id, score) in enumerate(vector_results, 1):
            rrf_scores[chunk_id] += self.weights["vector"] / (self.rrf_k + rank)
            score_details[chunk_id]["vector_score"] = score

        for rank, (chunk_id, score) in enumerate(keyword_results, 1):
            rrf_scores[chunk_id] += self.weights["keyword"] / (self.rrf_k + rank)
            score_details[chunk_id]["keyword_score"] = score

        ranked = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)

        top_k = final_top_k if final_top_k is not None else self.final_top_k
        chunk_map = {c["id"]: c for c in chunks}
        results = []
        for chunk_id, rrf_score in ranked[:top_k]:
            chunk = chunk_map.get(chunk_id)
            if chunk:
                details = score_details[chunk_id]
                results.append({
                    "chunk_id": chunk_id,
                    "doc_id": chunk.get("doc_id", ""),
                    "rrf_score": rrf_score,
                    "content": chunk.get("content", ""),
                    "source": chunk.get("filename", ""),
                    "bm25_score": details.get("bm25_score"),
                    "vector_score": details.get("vector_score"),
                    "keyword_score": details.get("keyword_score"),
                })

        return results
