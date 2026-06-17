from typing import List, Dict, Tuple, Optional
from app.core.config import VECTOR_TOP_K, VECTOR_SCORE_THRESHOLD, EMBEDDING_PROVIDER, DASHSCOPE_EMBEDDING_DIM
from app.services.chroma_service import chroma_service
from app.services.embedding_service import embedding_service


class VectorRetriever:
    def __init__(self, collection_name: str = "default"):
        self.collection_name = collection_name
        self.top_k = VECTOR_TOP_K
        self.score_threshold = VECTOR_SCORE_THRESHOLD
        self._fallback_dim = 4096 if EMBEDDING_PROVIDER == "ollama" else DASHSCOPE_EMBEDDING_DIM

    async def embed_query(self, query: str) -> List[float]:
        embeddings = await embedding_service.embed([query])
        return embeddings[0] if embeddings else [0.0] * self._fallback_dim

    def clear_cache(self):
        embedding_service.clear_cache()

    @staticmethod
    def cosine_similarity(a: List[float], b: List[float]) -> float:
        if not a or not b:
            return 0.0
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = sum(x * x for x in a) ** 0.5
        norm_b = sum(x * x for x in b) ** 0.5
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    async def search(self, query: str, chunks: List[Dict], user_id: str, top_k: int = 20, kb_id: Optional[str] = None) -> List[Tuple[str, float]]:
        """Search at chunk level. Each chunk must have 'id' and 'content'."""
        if kb_id:
            chroma_results = await chroma_service.search(kb_id, query, user_id, top_k=top_k)
            results = []
            for item in chroma_results:
                chunk_id = item["id"]
                distance = item["distance"]
                similarity = 1.0 - distance if distance <= 1.0 else 0.0
                if similarity >= self.score_threshold:
                    results.append((chunk_id, similarity))
            return results
        else:
            query_embedding = await self.embed_query(query)
            results = []
            for chunk in chunks:
                if chunk.get("user_id") != user_id:
                    continue
                chunk_embedding = await self.embed_query(chunk["content"][:2000])
                similarity = self.cosine_similarity(query_embedding, chunk_embedding)
                if similarity >= self.score_threshold:
                    results.append((chunk["id"], similarity))
            results.sort(key=lambda x: x[1], reverse=True)
            return results[:top_k]
