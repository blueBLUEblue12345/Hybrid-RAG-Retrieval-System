import pytest
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.keyword_retriever import KeywordRetriever


class TestBM25Retriever:
    @pytest.fixture
    def retriever(self):
        return BM25Retriever(k1=1.5, b=0.75)

    @pytest.fixture
    def sample_docs(self):
        return [
            {"id": "doc1", "content": "RAG系统使用混合检索策略结合BM25和向量检索", "filename": "doc1.txt", "user_id": "u1"},
            {"id": "doc2", "content": "BM25是一种基于词频的检索算法", "filename": "doc2.txt", "user_id": "u1"},
            {"id": "doc3", "content": "向量检索使用嵌入模型计算语义相似度", "filename": "doc3.txt", "user_id": "u1"},
        ]

    def test_build_index(self, retriever, sample_docs):
        retriever.build_index(sample_docs)
        assert len(retriever.chunk_ids) == 3
        assert len(retriever.corpus_tokens) == 3
        assert retriever.avgdl > 0

    def test_search_finds_relevant(self, retriever, sample_docs):
        retriever.build_index(sample_docs)
        results = retriever.search("BM25检索")
        assert len(results) > 0
        doc_ids = [r[0] for r in results]
        assert "doc1" in doc_ids
        assert "doc2" in doc_ids

    def test_search_empty_query(self, retriever, sample_docs):
        retriever.build_index(sample_docs)
        results = retriever.search("")
        assert len(results) == 0

    def test_search_no_match(self, retriever, sample_docs):
        retriever.build_index(sample_docs)
        results = retriever.search("xyzxyzxyznotexistkeyword")
        assert len(results) == 0

    def test_search_top_k(self, retriever, sample_docs):
        retriever.build_index(sample_docs)
        results = retriever.search("检索", top_k=1)
        assert len(results) <= 1

    def test_search_returns_scores(self, retriever, sample_docs):
        retriever.build_index(sample_docs)
        results = retriever.search("BM25检索")
        for doc_id, score in results:
            assert score > 0

    def test_tokenize_removes_stop_words(self, retriever):
        tokens = retriever._tokenize("的 在 是 我 bm25检索")
        assert "的" not in tokens
        assert "bm25检索" in "".join(tokens)

    def test_rebuild_index(self, retriever, sample_docs):
        retriever.build_index(sample_docs)
        new_docs = [{"id": "doc4", "content": "新文档内容测试", "filename": "doc4.txt", "user_id": "u1"}]
        retriever.build_index(new_docs)
        assert len(retriever.chunk_ids) == 1
        assert retriever.chunk_ids[0] == "doc4"


class TestKeywordRetriever:
    @pytest.fixture
    def retriever(self):
        return KeywordRetriever()

    @pytest.fixture
    def sample_docs(self):
        return [
            {"id": "doc1", "content": "混合检索策略用于文档检索系统中"},
            {"id": "doc2", "content": "关键词提取是文本分析的重要步骤"},
            {"id": "doc3", "content": "机器学习模型需要大量训练数据"},
        ]

    def test_search_finds_by_keyword(self, retriever, sample_docs):
        results = retriever.search("检索", sample_docs)
        assert len(results) > 0
        assert results[0][0] == "doc1"

    def test_search_no_match(self, retriever, sample_docs):
        results = retriever.search("xyznotexist", sample_docs)
        assert len(results) == 0

    def test_search_returns_scores(self, retriever, sample_docs):
        results = retriever.search("检索 文档", sample_docs)
        for doc_id, score in results:
            assert 0 < score <= 1.0

    def test_extract_keywords(self, retriever):
        keywords = retriever._extract_keywords("测试BM25算法2026版")
        assert len(keywords) >= 3
        has_test = any("测试" in kw or "试" in kw for kw in keywords)
        assert has_test

    def test_empty_query(self, retriever, sample_docs):
        results = retriever.search("", sample_docs)
        assert len(results) == 0
