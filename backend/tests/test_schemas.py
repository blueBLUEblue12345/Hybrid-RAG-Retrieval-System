import pytest
from pydantic import ValidationError
from app.schemas import (
    LoginRequest, RegisterRequest, TokenResponse, RefreshRequest,
    UserResponse, UserUpdateRequest, UserListResponse,
    DocumentResponse, DocumentListResponse,
    KBCreateRequest, KBResponse, KBListResponse,
    ChatMessageRequest, ChatSessionResponse, ChatMessageResponse,
    RetrievalRequest, RetrievalResponse, RetrievalResult,
    HealthResponse,
)


class TestAuthSchemas:
    def test_login_request_valid(self):
        req = LoginRequest(username="admin", password="password123")
        assert req.username == "admin"
        assert req.password == "password123"

    def test_login_request_invalid_short_password(self):
        with pytest.raises(ValidationError):
            LoginRequest(username="admin", password="12345")

    def test_login_request_invalid_empty_username(self):
        with pytest.raises(ValidationError):
            LoginRequest(username="", password="password123")

    def test_register_request_valid(self):
        req = RegisterRequest(username="newuser", email="new@example.com", password="password123")
        assert req.username == "newuser"
        assert req.email == "new@example.com"

    def test_token_response_valid(self):
        resp = TokenResponse(access_token="abc", refresh_token="def", expires_in=3600)
        assert resp.token_type == "bearer"

    def test_refresh_request_valid(self):
        req = RefreshRequest(token="some_token")
        assert req.token == "some_token"


class TestUserSchemas:
    def test_user_response_valid(self):
        resp = UserResponse(id="u1", username="user1", email="u@e.com", role="user", is_active=True, created_at="2024-01-01")
        assert resp.username == "user1"

    def test_user_list_response(self):
        users = [UserResponse(id="u1", username="u1", email="u1@e.com", role="user", is_active=True, created_at="")]
        resp = UserListResponse(users=users, total=1)
        assert resp.total == 1


class TestDocumentSchemas:
    def test_document_response(self):
        resp = DocumentResponse(id="d1", filename="test.pdf", file_type="pdf", file_size=1024, status="completed", chunk_count=5, created_at="")
        assert resp.filename == "test.pdf"

    def test_document_list_response(self):
        docs = [DocumentResponse(id="d1", filename="t.pdf", file_type="pdf", file_size=100, status="done", chunk_count=1, created_at="")]
        resp = DocumentListResponse(documents=docs, total=1)
        assert resp.total == 1


class TestKnowledgeSchemas:
    def test_kb_create_request(self):
        req = KBCreateRequest(name="知识库1", description="描述")
        assert req.name == "知识库1"

    def test_kb_create_request_minimal(self):
        req = KBCreateRequest(name="知识库1")
        assert req.description is None

    def test_kb_response(self):
        resp = KBResponse(id="kb1", user_id="u1", name="KB1", description="desc", document_count=5, created_at="", updated_at="")
        assert resp.document_count == 5

    def test_kb_list_response(self):
        kbs = [KBResponse(id="kb1", user_id="u1", name="KB1", description="", document_count=0, created_at="", updated_at="")]
        resp = KBListResponse(knowledge_bases=kbs, total=1)
        assert resp.total == 1


class TestChatSchemas:
    def test_chat_message_request(self):
        req = ChatMessageRequest(message="你好")
        assert req.message == "你好"
        assert req.session_id is None

    def test_chat_message_request_with_session(self):
        req = ChatMessageRequest(message="你好", session_id="s1", kb_id="kb1")
        assert req.session_id == "s1"
        assert req.kb_id == "kb1"

    def test_chat_session_response(self):
        resp = ChatSessionResponse(id="s1", user_id="u1", title="会话", created_at="", updated_at="")
        assert resp.title == "会话"

    def test_chat_message_response(self):
        resp = ChatMessageResponse(id=1, role="user", content="你好", sources=["doc1"], created_at="")
        assert resp.sources == ["doc1"]


class TestRetrievalSchemas:
    def test_retrieval_request(self):
        req = RetrievalRequest(query="测试查询")
        assert req.query == "测试查询"
        assert req.top_k == 5

    def test_retrieval_request_custom_top_k(self):
        req = RetrievalRequest(query="测试", top_k=10)
        assert req.top_k == 10

    def test_retrieval_request_invalid_top_k(self):
        with pytest.raises(ValidationError):
            RetrievalRequest(query="测试", top_k=0)
        with pytest.raises(ValidationError):
            RetrievalRequest(query="测试", top_k=21)

    def test_retrieval_result(self):
        result = RetrievalResult(doc_id="d1", score=0.95, content="内容", source="doc1.txt")
        assert result.score == 0.95

    def test_retrieval_response(self):
        results = [RetrievalResult(doc_id="d1", score=0.95, content="内容", source="doc1.txt")]
        resp = RetrievalResponse(results=results, query="测试", retrieval_time_ms=12.5)
        assert resp.retrieval_time_ms == 12.5


class TestHealthSchema:
    def test_health_response(self):
        resp = HealthResponse(status="ok", version="2.0.0")
        assert resp.status == "ok"
        assert resp.version == "2.0.0"
