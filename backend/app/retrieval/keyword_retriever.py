import re
from typing import List, Dict, Tuple


class KeywordRetriever:
    def __init__(self):
        self.patterns = [
            r'[\u4e00-\u9fa5]{2,}',
            r'[A-Za-z]+',
            r'\d+',
        ]

    def search(self, query: str, chunks: List[Dict]) -> List[Tuple[str, float]]:
        """Search at chunk level. Each chunk must have 'id' and 'content'."""
        keywords = self._extract_keywords(query)
        if not keywords:
            return []

        ranked = []
        for chunk in chunks:
            content = chunk.get("content", "").lower()
            match_count = sum(1 for kw in keywords if kw.lower() in content)
            if match_count > 0:
                score = match_count / len(keywords)
                ranked.append((chunk["id"], score))

        return sorted(ranked, key=lambda x: x[1], reverse=True)

    def _extract_keywords(self, query: str) -> List[str]:
        keywords = set()
        for pattern in self.patterns:
            keywords.update(re.findall(pattern, query))
        return list(keywords)
