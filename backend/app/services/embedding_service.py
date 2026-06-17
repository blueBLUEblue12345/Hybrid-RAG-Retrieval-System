from typing import List, Dict, Optional
import httpx
from app.core.config import (
    EMBEDDING_PROVIDER, OLLAMA_BASE_URL, OLLAMA_EMBEDDING_MODEL,
    DASHSCOPE_API_KEY, DASHSCOPE_BASE_URL, DASHSCOPE_EMBEDDING_MODEL, DASHSCOPE_EMBEDDING_DIM
)


class EmbeddingService:
    def __init__(self):
        self.provider = EMBEDDING_PROVIDER
        self._cache: Dict[str, List[float]] = {}

    async def embed(self, texts: List[str]) -> List[List[float]]:
        results = []
        to_fetch = []
        indices = []

        for i, text in enumerate(texts):
            cache_key = f"emb:{text}"
            if cache_key in self._cache:
                results.append((i, self._cache[cache_key]))
            else:
                to_fetch.append(text)
                indices.append(i)

        if to_fetch:
            if self.provider == "dashscope":
                embeddings = await self._dashscope_embed(to_fetch)
            else:
                embeddings = await self._ollama_embed(to_fetch)

            for idx, emb in zip(indices, embeddings):
                cache_key = f"emb:{texts[idx]}"
                self._cache[cache_key] = emb
                results.append((idx, emb))

        results.sort(key=lambda x: x[0])
        return [r[1] for r in results]

    async def _ollama_embed(self, texts: List[str]) -> List[List[float]]:
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    f"{OLLAMA_BASE_URL}/api/embed",
                    json={"model": OLLAMA_EMBEDDING_MODEL, "input": texts},
                )
                resp.raise_for_status()
                data = resp.json()
                return data["embeddings"]
        except Exception:
            return [[0.0] * 4096 for _ in texts]

    async def _dashscope_embed(self, texts: List[str]) -> List[List[float]]:
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    f"{DASHSCOPE_BASE_URL}/embeddings",
                    headers={
                        "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": DASHSCOPE_EMBEDDING_MODEL,
                        "input": texts,
                        "dimensions": DASHSCOPE_EMBEDDING_DIM,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                return [item["embedding"] for item in data["data"]]
        except Exception:
            return [[0.0] * DASHSCOPE_EMBEDDING_DIM for _ in texts]

    def clear_cache(self):
        self._cache.clear()


embedding_service = EmbeddingService()
