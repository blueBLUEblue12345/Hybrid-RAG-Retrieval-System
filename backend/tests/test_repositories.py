import pytest
from datetime import datetime, timedelta
from app.repositories.user_repository import create_user, get_user_by_username, get_user_by_id, list_users, update_user, blacklist_token, is_token_blacklisted
from app.repositories.document_repository import create_document, get_document_by_id, list_documents, delete_document, get_documents_by_user_id
from app.repositories.knowledge_repository import create_kb, get_kb_by_id, list_kbs, delete_kb, add_document_to_kb
from app.repositories.chat_repository import create_session, get_session_by_id, list_sessions, delete_session, create_message, get_messages_by_session


class TestUserRepository:
    def test_create_user(self, db_session):
        user = create_user(db_session, "u1", "testuser", "test@example.com", "hash123", "user")
        assert user["id"] == "u1"
        assert user["username"] == "testuser"
        assert user["email"] == "test@example.com"
        assert user["role"] == "user"
        assert user["is_active"] is True

    def test_get_user_by_username(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        user = get_user_by_username(db_session, "testuser")
        assert user is not None
        assert user["username"] == "testuser"
        assert get_user_by_username(db_session, "nonexistent") is None

    def test_get_user_by_id(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        user = get_user_by_id(db_session, "u1")
        assert user is not None
        assert user["id"] == "u1"
        assert get_user_by_id(db_session, "nonexistent") is None

    def test_list_users(self, db_session):
        create_user(db_session, "u1", "user1", "u1@example.com", "hash1")
        create_user(db_session, "u2", "user2", "u2@example.com", "hash2")
        users = list_users(db_session, skip=0, limit=10)
        assert len(users) == 2

    def test_update_user(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        updated = update_user(db_session, "u1", role="admin")
        assert updated["role"] == "admin"
        assert update_user(db_session, "nonexistent", role="admin") is None

    def test_blacklist_token(self, db_session):
        future = datetime.utcnow() + timedelta(hours=1)
        blacklist_token(db_session, "jti_123", future)
        assert is_token_blacklisted(db_session, "jti_123") is True
        assert is_token_blacklisted(db_session, "jti_456") is False


class TestDocumentRepository:
    def test_create_document(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        doc = create_document(db_session, "d1", "u1", "test.pdf", "pdf", 1024, "/path/to/test.pdf")
        assert doc.id == "d1"
        assert doc.filename == "test.pdf"
        assert doc.status == "processing"

    def test_get_document_by_id(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        create_document(db_session, "d1", "u1", "test.pdf", "pdf", 1024, "/path/to/test.pdf")
        doc = get_document_by_id(db_session, "d1", "u1")
        assert doc is not None
        assert get_document_by_id(db_session, "d1", "u2") is None
        assert get_document_by_id(db_session, "nonexistent", "u1") is None

    def test_list_documents(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        create_document(db_session, "d1", "u1", "test1.pdf", "pdf", 100, "/p1")
        create_document(db_session, "d2", "u1", "test2.pdf", "pdf", 200, "/p2")
        docs, total = list_documents(db_session, "u1", 0, 10)
        assert total == 2
        assert len(docs) == 2


class TestKnowledgeRepository:
    def test_create_and_get_kb(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        kb = create_kb(db_session, "kb1", "u1", "测试知识库", "这是一个测试知识库")
        assert kb.id == "kb1"
        assert kb.name == "测试知识库"
        result = get_kb_by_id(db_session, "kb1", "u1")
        assert result is not None
        assert get_kb_by_id(db_session, "kb1", "u2") is None

    def test_list_kbs(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        create_kb(db_session, "kb1", "u1", "KB1", "desc1")
        create_kb(db_session, "kb2", "u1", "KB2", "desc2")
        kbs = list_kbs(db_session, "u1")
        assert len(kbs) == 2

    def test_delete_kb(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        create_kb(db_session, "kb1", "u1", "KB1", "desc")
        kb = get_kb_by_id(db_session, "kb1", "u1")
        assert kb is not None
        delete_kb(db_session, kb)
        assert get_kb_by_id(db_session, "kb1", "u1") is None


class TestChatRepository:
    def test_create_and_get_session(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        session = create_session(db_session, "s1", "u1", "测试会话")
        assert session.id == "s1"
        assert session.title == "测试会话"
        result = get_session_by_id(db_session, "s1", "u1")
        assert result is not None
        assert get_session_by_id(db_session, "s1", "u2") is None

    def test_create_and_get_messages(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        create_session(db_session, "s1", "u1", "测试会话")
        msg1 = create_message(db_session, "s1", "user", "你好")
        msg2 = create_message(db_session, "s1", "assistant", "你好！有什么可以帮助你的？")
        messages = get_messages_by_session(db_session, "s1")
        assert len(messages) == 2
        assert messages[0].role == "user"
        assert messages[1].role == "assistant"

    def test_delete_session(self, db_session):
        create_user(db_session, "u1", "testuser", "test@example.com", "hash123")
        create_session(db_session, "s1", "u1", "测试会话")
        session = get_session_by_id(db_session, "s1", "u1")
        delete_session(db_session, session)
        assert get_session_by_id(db_session, "s1", "u1") is None
