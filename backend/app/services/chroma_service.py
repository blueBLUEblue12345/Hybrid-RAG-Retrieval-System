from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from app.core.config import CHROMA_DIR, CHROMA_COLLECTION_PREFIX
from app.services.embedding_service import embedding_service


class ChromaService:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    def _get_collection_name(self, kb_id: str) -> str:
        return f"{CHROMA_COLLECTION_PREFIX}{kb_id}"

    def get_collection(self, kb_id: str):
        name = self._get_collection_name(kb_id)
        return self.client.get_or_create_collection(name=name)

    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        return await embedding_service.embed(texts)

    async def add_documents(
        self,
        kb_id: str,
        doc_id: str,
        chunks: List[str],
        user_id: str,
        filename: str,
    ):
        collection = self.get_collection(kb_id)
        embeddings = await self.embed_texts(chunks)
        ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
        metadatas = [
            {"doc_id": doc_id, "user_id": user_id, "chunk_idx": i, "filename": filename}
            for i in range(len(chunks))
        ]
        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas,
        )

    async def search(
        self,
        kb_id: str,
        query: str,
        user_id: str,
        top_k: int = 20,
    ) -> List[Dict]:
        collection = self.get_collection(kb_id)
        query_embedding = (await self.embed_texts([query]))[0]
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where={"user_id": user_id},
            include=["documents", "metadatas", "distances"],
        )
        items = []
        if results and results["ids"] and results["ids"][0]:
            for i, doc_id in enumerate(results["ids"][0]):
                items.append({
                    "id": doc_id,
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i],
                })
        return items

    def delete_document(self, kb_id: str, doc_id: str):
        collection = self.get_collection(kb_id)
        try:
            collection.delete(where={"doc_id": doc_id})
        except Exception:
            pass

    def delete_collection(self, kb_id: str):
        name = self._get_collection_name(kb_id)
        try:
            self.client.delete_collection(name=name)
        except Exception:
            pass

    def ensure_initialized(self):
        return self.client

    def clear_cache(self):
        embedding_service.clear_cache()


chroma_service = ChromaService()

