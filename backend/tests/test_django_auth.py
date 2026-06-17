import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.models import Base
from app.core.config import USER_AUTH_BACKEND


TEST_DATABASE_URL = "sqlite:///./test_rag.db"


@pytest.fixture(scope="function")
def db_session():
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


class TestDjangoUserServiceUnit:
    """Unit tests for DjangoUserService with mocked HTTP calls."""

    @pytest.mark.asyncio
    async def test_login_success(self):
        from app.services.django_user_service import DjangoUserService
        service = DjangoUserService()

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "token": "django_token_xxx",
            "user": {"id": 1, "username": "django_user", "email": "django@example.com"},
        }

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.post = AsyncMock(return_value=mock_response)
            result = await service.login("django_user", "password123")

        assert result is not None
        assert result["user"]["username"] == "django_user"

    @pytest.mark.asyncio
    async def test_login_failure(self):
        from app.services.django_user_service import DjangoUserService
        service = DjangoUserService()

        mock_response = MagicMock()
        mock_response.status_code = 401

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.post = AsyncMock(return_value=mock_response)
            result = await service.login("wrong_user", "wrong_pass")

        assert result is None

    @pytest.mark.asyncio
    async def test_login_network_error(self):
        from app.services.django_user_service import DjangoUserService
        service = DjangoUserService()

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.post = AsyncMock(side_effect=Exception("Connection refused"))
            result = await service.login("user", "password123")

        assert result is None

    @pytest.mark.asyncio
    async def test_register_success(self):
        from app.services.django_user_service import DjangoUserService
        service = DjangoUserService()

        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_response.json.return_value = {
            "user": {"id": 2, "username": "newuser", "email": "new@example.com"},
        }

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.post = AsyncMock(return_value=mock_response)
            result = await service.register("newuser", "new@example.com", "password123")

        assert result is not None
        assert result["user"]["username"] == "newuser"

    @pytest.mark.asyncio
    async def test_verify_token_success(self):
        from app.services.django_user_service import DjangoUserService
        service = DjangoUserService()

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": 1, "username": "django_user", "email": "django@example.com",
        }

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(return_value=mock_response)
            result = await service.verify_token("valid_token")

        assert result is not None
        assert result["username"] == "django_user"

    @pytest.mark.asyncio
    async def test_verify_token_failure(self):
        from app.services.django_user_service import DjangoUserService
        service = DjangoUserService()

        mock_response = MagicMock()
        mock_response.status_code = 401

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(return_value=mock_response)
            result = await service.verify_token("invalid_token")

        assert result is None

    @pytest.mark.asyncio
    async def test_sync_user_to_local_new_user(self, db_session):
        from app.services.django_user_service import DjangoUserService
        service = DjangoUserService()

        user_data = {"id": "django_1", "username": "synced_user", "email": "synced@example.com"}
        result = await service.sync_user_to_local(db_session, user_data)

        assert result is not None
        assert result["username"] == "synced_user"
        assert result["django_user_id"] == "django_1"
        assert result["email"] == "synced@example.com"

    @pytest.mark.asyncio
    async def test_sync_user_to_local_existing_user(self, db_session):
        from app.repositories.user_repository import create_user
        from app.services.django_user_service import DjangoUserService
        from app.core.security import hash_password

        create_user(db_session, "local_1", "existing_user", "existing@example.com", hash_password("pass"))

        service = DjangoUserService()
        user_data = {"id": "django_2", "username": "existing_user", "email": "existing@example.com"}
        result = await service.sync_user_to_local(db_session, user_data)

        assert result is not None
        assert result["username"] == "existing_user"
        assert result["django_user_id"] == "django_2"

    @pytest.mark.asyncio
    async def test_sync_user_to_local_updates_django_id(self, db_session):
        from app.repositories.user_repository import create_user
        from app.services.django_user_service import DjangoUserService
        from app.core.security import hash_password

        create_user(db_session, "local_2", "update_user", "update@example.com", hash_password("pass"))

        service = DjangoUserService()
        user_data = {"id": "django_new", "username": "update_user", "email": "update@example.com"}
        result = await service.sync_user_to_local(db_session, user_data)

        assert result is not None
        assert result["django_user_id"] == "django_new"


class TestDjangoAuthIntegration:
    """Integration tests for auth API in Django mode using mocked Django service."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self._orig_backend = USER_AUTH_BACKEND

    def teardown_method(self):
        import app.core.config as config
        config.USER_AUTH_BACKEND = self._orig_backend

    @pytest.mark.asyncio
    async def test_authenticate_user_django_mode(self, db_session):
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"
        from app.services.django_user_service import authenticate_user

        mock_login_response = {
            "token": "django_tok",
            "user": {"id": "d_1", "username": "django_user", "email": "d@example.com"},
        }

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=mock_login_response)):
            result = await authenticate_user(db_session, "django_user", "pass")

        assert result is not None
        assert result["username"] == "django_user"
        assert result["django_user_id"] == "d_1"

    @pytest.mark.asyncio
    async def test_authenticate_user_django_mode_failure(self, db_session):
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"
        from app.services.django_user_service import authenticate_user

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=None)):
            result = await authenticate_user(db_session, "wrong", "wrong")

        assert result is None

    @pytest.mark.asyncio
    async def test_register_user_django_mode(self, db_session):
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"
        from app.services.django_user_service import register_user

        mock_register_response = {
            "user": {"id": "d_2", "username": "new_django", "email": "new@example.com"},
        }

        with patch("app.services.django_user_service.django_user_service.register", new=AsyncMock(return_value=mock_register_response)):
            result = await register_user(db_session, "new_django", "new@example.com", "pass")

        assert result is not None
        assert result["username"] == "new_django"
        assert result["django_user_id"] == "d_2"

    @pytest.mark.asyncio
    async def test_register_user_django_mode_failure(self, db_session):
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"
        from app.services.django_user_service import register_user

        with patch("app.services.django_user_service.django_user_service.register", new=AsyncMock(return_value=None)):
            result = await register_user(db_session, "dup", "dup@example.com", "pass")

        assert result is None

    def test_local_mode_fallback(self, db_session):
        """Verify local mode is unchanged when USER_AUTH_BACKEND is 'local'."""
        from app.repositories.user_repository import get_user_by_username, create_user
        from app.core.security import hash_password

        create_user(db_session, "local_u1", "local_user", "local@example.com", hash_password("correct_pass"))

        # Local mode should work as before - not use Django at all
        user = get_user_by_username(db_session, "local_user")
        assert user is not None
        assert user["username"] == "local_user"
        assert user["django_user_id"] is None


class TestUserModelDjangoField:
    def test_django_user_id_column_exists(self, db_session):
        from app.models.models import User
        user = User(
            id="test_dj_id",
            username="dj_test",
            email="dj_test@example.com",
            password_hash="hash",
            django_user_id="ext_django_123",
        )
        db_session.add(user)
        db_session.commit()

        fetched = db_session.query(User).filter(User.id == "test_dj_id").first()
        assert fetched is not None
        assert fetched.django_user_id == "ext_django_123"

    def test_django_user_id_nullable(self, db_session):
        from app.models.models import User
        user = User(
            id="no_dj_id",
            username="no_dj",
            email="no_dj@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.commit()

        fetched = db_session.query(User).filter(User.id == "no_dj_id").first()
        assert fetched is not None
        assert fetched.django_user_id is None

    def test_repository_includes_django_user_id(self, db_session):
        from app.repositories.user_repository import create_user, get_user_by_id
        from app.core.security import hash_password

        user = create_user(db_session, "u_repo_dj", "repo_dj", "repo_dj@example.com", hash_password("p"))
        assert "django_user_id" in user
        assert user["django_user_id"] is None

        from app.repositories.user_repository import update_user
        update_user(db_session, "u_repo_dj", django_user_id="ext_repo_1")
        updated = get_user_by_id(db_session, "u_repo_dj")
        assert updated["django_user_id"] == "ext_repo_1"
