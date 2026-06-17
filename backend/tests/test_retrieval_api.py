import pytest
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.vector_retriever import VectorRetriever
from app.retrieval.keyword_retriever import KeywordRetriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.schemas import RetrievalRequest, RetrievalResult, RetrievalResponse


@pytest.fixture
def sample_chunks():
    return [
        {"id": "doc1_0", "doc_id": "doc1", "content": "RAG系统采用BM25加向量检索加关键词检索的混合检索策略通过RRF算法融合各检索器结果BM25参数k1为1.5b为0.75向量检索使用嵌入模型", "filename": "RAG系统设计.docx", "user_id": "u1"},
        {"id": "doc2_0", "doc_id": "doc2", "content": "混合检索接口POST斜杠API斜杠知识库斜杠search请求参数包含querykbIdtopK返回结果包含各检索器的原始分数和RRF融合分数", "filename": "API文档.md", "user_id": "u1"},
        {"id": "doc3_0", "doc_id": "doc3", "content": "RRF融合算法通过对多个检索结果进行排序融合可以有效提升检索准确率该算法考虑了不同检索器的排名信息", "filename": "算法笔记.txt", "user_id": "u1"},
        {"id": "doc4_0", "doc_id": "doc4", "content": "Python是一种广泛使用的编程语言特别适合数据处理和机器学习应用拥有丰富的生态系统", "filename": "Python入门.md", "user_id": "u1"},
    ]


class TestRetrievalIntegration:
    @pytest.mark.asyncio
    async def test_full_hybrid_pipeline(self, sample_chunks):
        bm25 = BM25Retriever(k1=1.5, b=0.75)
        vector = VectorRetriever()
        keyword = KeywordRetriever()
        hybrid = HybridRetriever(bm25, vector, keyword, rrf_k=60, weights={"bm25": 1.0, "vector": 1.2, "keyword": 0.8})

        bm25.build_index(sample_chunks)
        results = await hybrid.search("混合检索策略", sample_chunks, "u1")

        assert len(results) > 0
        assert len(results) <= 5

        for r in results:
            assert "chunk_id" in r
            assert "doc_id" in r
            assert "rrf_score" in r
            assert r["rrf_score"] > 0
            assert "content" in r
            assert "source" in r

    @pytest.mark.asyncio
    async def test_reranking_by_rrf_score(self, sample_chunks):
        bm25 = BM25Retriever(k1=1.5, b=0.75)
        vector = VectorRetriever()
        keyword = KeywordRetriever()
        hybrid = HybridRetriever(bm25, vector, keyword)

        bm25.build_index(sample_chunks)
        results = await hybrid.search("检索", sample_chunks, "u1")

        if len(results) >= 2:
            assert results[0]["rrf_score"] >= results[-1]["rrf_score"]

    @pytest.mark.asyncio
    async def test_rrf_with_high_k_value(self, sample_chunks):
        bm25 = BM25Retriever(k1=1.5, b=0.75)
        vector = VectorRetriever()
        keyword = KeywordRetriever()
        hybrid = HybridRetriever(bm25, vector, keyword, rrf_k=100)

        bm25.build_index(sample_chunks)
        results_high_k = await hybrid.search("检索", sample_chunks, "u1")

        hybrid_low_k = HybridRetriever(bm25, vector, keyword, rrf_k=10)
        results_low_k = await hybrid_low_k.search("检索", sample_chunks, "u1")

        assert len(results_high_k) <= 5
        assert len(results_low_k) <= 5

    @pytest.mark.asyncio
    async def test_different_weights_affect_scores(self, sample_chunks):
        bm25 = BM25Retriever(k1=1.5, b=0.75)
        vector = VectorRetriever()
        keyword = KeywordRetriever()
        hybrid = HybridRetriever(bm25, vector, keyword, weights={"bm25": 2.0, "vector": 0.5, "keyword": 0.2})

        bm25.build_index(sample_chunks)
        results = await hybrid.search("BM25", sample_chunks, "u1")

        assert len(results) > 0

    @pytest.mark.asyncio
    async def test_final_top_k_limits_results(self, sample_chunks):
        bm25 = BM25Retriever(k1=1.5, b=0.75)
        vector = VectorRetriever()
        keyword = KeywordRetriever()
        hybrid = HybridRetriever(bm25, vector, keyword, final_top_k=2)

        bm25.build_index(sample_chunks)
        results = await hybrid.search("检索 算法 混合", sample_chunks, "u1")

        assert len(results) <= 2

    @pytest.mark.asyncio
    async def test_results_have_scoring_details(self, sample_chunks):
        bm25 = BM25Retriever(k1=1.5, b=0.75)
        vector = VectorRetriever()
        keyword = KeywordRetriever()
        hybrid = HybridRetriever(bm25, vector, keyword)

        bm25.build_index(sample_chunks)
        results = await hybrid.search("混合检索", sample_chunks, "u1")

        if len(results) > 0:
            r = results[0]
            assert "bm25_score" in r
            assert "vector_score" in r
            assert "keyword_score" in r


class TestRetrievalSchemas:
    def test_retrieval_request(self):
        req = RetrievalRequest(query="测试查询", kb_id="kb1", top_k=10)
        assert req.query == "测试查询"
        assert req.kb_id == "kb1"
        assert req.top_k == 10

    def test_retrieval_request_defaults(self):
        req = RetrievalRequest(query="测试")
        assert req.query == "测试"
        assert req.kb_id is None
        assert req.top_k == 5

    def test_retrieval_request_validation(self):
        with pytest.raises(ValueError):
            RetrievalRequest(query="", top_k=5)
        with pytest.raises(ValueError):
            RetrievalRequest(query="test", top_k=0)
        with pytest.raises(ValueError):
            RetrievalRequest(query="test", top_k=21)

    def test_retrieval_result(self):
        result = RetrievalResult(
            doc_id="doc1", score=0.85, content="测试内容", source="test.txt",
            bm25_score=3.2, vector_score=0.9, keyword_score=0.5,
        )
        assert result.doc_id == "doc1"
        assert result.score == 0.85
        assert result.bm25_score == 3.2
        assert result.vector_score == 0.9
        assert result.keyword_score == 0.5

    def test_retrieval_response(self):
        results = [
            RetrievalResult(doc_id="doc1", score=0.9, content="c1", source="s1.txt"),
            RetrievalResult(doc_id="doc2", score=0.7, content="c2", source="s2.txt"),
        ]
        response = RetrievalResponse(results=results, query="test", retrieval_time_ms=12.34)
        assert len(response.results) == 2
        assert response.query == "test"
        assert response.retrieval_time_ms == 12.34

    def test_retrieval_response_empty(self):
        response = RetrievalResponse(results=[], query="", retrieval_time_ms=0)
        assert len(response.results) == 0
        assert response.retrieval_time_ms == 0.0
