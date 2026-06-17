from typing import List, Dict, Tuple
import jieba
from app.core.config import BM25_K1, BM25_B

STOP_WORDS = frozenset({
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个",
    "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好",
    "自己", "这", "那", "里", "啊", "呢", "吧", "吗", "什么", "怎么", "为什么",
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being", "have",
    "has", "had", "do", "does", "did", "will", "would", "could", "should", "may",
    "might", "shall", "can", "need", "dare", "ought", "used", "to", "of", "in",
    "for", "on", "with", "at", "by", "from", "as", "into", "through", "during",
    "before", "after", "above", "below", "between", "under", "again", "further",
    "then", "once", "here", "there", "when", "where", "why", "how", "all", "each",
    "few", "more", "most", "other", "some", "such", "no", "nor", "not", "only",
    "own", "same", "so", "than", "too", "very", "s", "t", "just", "don", "now",
})


class BM25Retriever:
    def __init__(self, k1: float = BM25_K1, b: float = BM25_B):
        self.k1 = k1
        self.b = b
        self.chunk_ids: List[str] = []
        self.corpus_tokens: List[List[str]] = []
        self.avgdl: float = 0.0
        self.idf: Dict[str, float] = {}
        self.doc_len: List[int] = []

    def build_index(self, chunks: List[Dict]):
        """Build BM25 index from chunks. Each chunk must have 'id' and 'content'."""
        self.chunk_ids = [chunk["id"] for chunk in chunks]
        self.corpus_tokens = [self._tokenize(chunk["content"]) for chunk in chunks]
        self.doc_len = [len(tokens) for tokens in self.corpus_tokens]
        self.avgdl = sum(self.doc_len) / len(self.doc_len) if self.doc_len else 1.0
        self._compute_idf()

    def search(self, query: str, top_k: int = 20) -> List[Tuple[str, float]]:
        """Return list of (chunk_id, score) tuples."""
        query_tokens = self._tokenize(query)
        scores = [0.0] * len(self.chunk_ids)

        for token in query_tokens:
            idf = self.idf.get(token, 0.0)
            if idf <= 0:
                continue
            for i, tokens in enumerate(self.corpus_tokens):
                tf = tokens.count(token)
                doc_len = self.doc_len[i]
                numerator = tf * (self.k1 + 1)
                denominator = tf + self.k1 * (1 - self.b + self.b * doc_len / self.avgdl)
                scores[i] += idf * numerator / denominator

        ranked = sorted(
            [(self.chunk_ids[i], scores[i]) for i in range(len(self.chunk_ids))],
            key=lambda x: x[1], reverse=True,
        )
        return [(chunk_id, score) for chunk_id, score in ranked if score > 0][:top_k]

    def _tokenize(self, text: str) -> List[str]:
        words = jieba.lcut(text.lower())
        return [w for w in words if len(w.strip()) > 0 and w not in STOP_WORDS]

    def _compute_idf(self):
        df: Dict[str, int] = {}
        n = len(self.corpus_tokens)
        for tokens in self.corpus_tokens:
            for token in set(tokens):
                df[token] = df.get(token, 0) + 1
        self.idf = {
            token: max(0.01, (n - count + 0.5) / (count + 0.5))
            for token, count in df.items()
        }
