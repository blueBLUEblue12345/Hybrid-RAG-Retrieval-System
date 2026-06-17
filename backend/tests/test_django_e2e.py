"""End-to-end integration tests for Django auth mode using FastAPI TestClient with mocked Django service."""
import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.models import Base
from app.core.database import get_db
from app.core.security import create_access_token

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


@pytest.fixture(scope="function")
def client(db_session):
    import app.core.config as config
    from app.main import app

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


VALID_PASS = "password123"


class TestDjangoLoginFlow:
    """Test the full login flow in Django mode."""

    def test_login_success_django_mode(self, client):
        """Login: Django auth succeeds → user synced → JWT issued."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        mock_django_response = {
            "token": "django_jwt_xxx",
            "user": {"id": 42, "username": "django_user", "email": "django@test.com"},
        }

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=mock_django_response)):
            response = client.post("/api/auth/login", json={
                "username": "django_user",
                "password": VALID_PASS,
            })

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] > 0

    def test_login_bad_credentials_django_mode(self, client):
        """Login: Django rejects credentials → 401."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=None)):
            response = client.post("/api/auth/login", json={
                "username": "wrong_user",
                "password": VALID_PASS,
            })

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data

    def test_login_django_service_down(self, client):
        """Login: Django service unreachable → 401."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=None)):
            response = client.post("/api/auth/login", json={
                "username": "user",
                "password": VALID_PASS,
            })

        assert response.status_code == 401

    def test_login_disabled_user_django_mode(self, client):
        """Login: User is disabled in Django → 403."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        mock_django_response = {
            "token": "tok",
            "user": {"id": 1, "username": "disabled_user", "email": "d@t.com", "is_active": False},
        }

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=mock_django_response)):
            response = client.post("/api/auth/login", json={
                "username": "disabled_user",
                "password": VALID_PASS,
            })

        assert response.status_code == 403


class TestDjangoRegisterFlow:
    """Test the full register flow in Django mode."""

    def test_register_success_django_mode(self, client):
        """Register: Django creates user → synced locally → JWT issued."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        mock_register_response = {
            "user": {"id": 99, "username": "new_django_user", "email": "new@test.com"},
        }

        with patch("app.services.django_user_service.django_user_service.register", new=AsyncMock(return_value=mock_register_response)):
            response = client.post("/api/auth/register", json={
                "username": "new_django_user",
                "email": "new@test.com",
                "password": VALID_PASS,
            })

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_register_failure_django_mode(self, client):
        """Register: Django rejects (e.g. duplicate) → 409."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        with patch("app.services.django_user_service.django_user_service.register", new=AsyncMock(return_value=None)):
            response = client.post("/api/auth/register", json={
                "username": "dup_user",
                "email": "dup@test.com",
                "password": VALID_PASS,
            })

        assert response.status_code == 409


class TestDjangoGetMeFlow:
    """Test the /me endpoint after Django auth."""

    def test_get_me_after_django_login(self, client):
        """/me returns django_user_id when in Django mode."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        mock_django_response = {
            "token": "django_jwt",
            "user": {"id": 77, "username": "me_user", "email": "me@test.com"},
        }

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=mock_django_response)):
            login_resp = client.post("/api/auth/login", json={
                "username": "me_user",
                "password": VALID_PASS,
            })
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]

        response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "me_user"
        assert data["django_user_id"] == "77"

    def test_get_me_local_mode_django_field_is_null(self, client, db_session):
        """/me in local mode includes django_user_id as null (from schema)."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "local"
        from app.repositories.user_repository import create_user
        from app.core.security import hash_password

        create_user(db_session, "local_me_id", "local_me", "local_me@test.com", hash_password(VALID_PASS))

        token = create_access_token("local_me_id", "local_me", "local_me@test.com")

        response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "local_me"
        assert data["django_user_id"] is None


class TestDjangoFullFlow:
    """Multi-step scenarios testing the full Django auth lifecycle."""

    def test_register_then_login_then_get_me(self, client):
        """Complete flow: register → login → verify identity."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        mock_register_response = {
            "user": {"id": 100, "username": "lifecycle_user", "email": "life@test.com"},
        }
        mock_login_response = {
            "token": "tok",
            "user": {"id": 100, "username": "lifecycle_user", "email": "life@test.com"},
        }

        with patch("app.services.django_user_service.django_user_service.register", new=AsyncMock(return_value=mock_register_response)):
            reg_resp = client.post("/api/auth/register", json={
                "username": "lifecycle_user", "email": "life@test.com", "password": VALID_PASS,
            })
        assert reg_resp.status_code == 200

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=mock_login_response)):
            login_resp = client.post("/api/auth/login", json={
                "username": "lifecycle_user", "password": VALID_PASS,
            })
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]

        me_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me_resp.status_code == 200
        assert me_resp.json()["username"] == "lifecycle_user"

    def test_multiple_django_users_isolated(self, client):
        """Two Django users login and get separate local accounts."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        user1 = {"token": "t1", "user": {"id": 10, "username": "alpha", "email": "a@t.com"}}
        user2 = {"token": "t2", "user": {"id": 20, "username": "beta", "email": "b@t.com"}}

        with patch("app.services.django_user_service.django_user_service.login") as mock_login:
            mock_login.side_effect = [user1, user2]

            r1 = client.post("/api/auth/login", json={"username": "alpha", "password": VALID_PASS + "1"})
            assert r1.status_code == 200

            r2 = client.post("/api/auth/login", json={"username": "beta", "password": VALID_PASS + "2"})
            assert r2.status_code == 200

            t1 = r1.json()["access_token"]
            t2 = r2.json()["access_token"]
            assert t1 != t2

            m1 = client.get("/api/auth/me", headers={"Authorization": f"Bearer {t1}"})
            m2 = client.get("/api/auth/me", headers={"Authorization": f"Bearer {t2}"})
            assert m1.json()["username"] == "alpha"
            assert m2.json()["username"] == "beta"


class TestDjangoTokenRefresh:
    """Token refresh still works in Django mode."""

    def test_refresh_token_django_mode(self, client):
        """Refresh token should work for Django-authenticated users."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        mock_django_response = {
            "token": "d_jwt",
            "user": {"id": 55, "username": "refresh_user", "email": "ref@test.com"},
        }

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=mock_django_response)):
            login_resp = client.post("/api/auth/login", json={
                "username": "refresh_user", "password": VALID_PASS,
            })
        assert login_resp.status_code == 200
        refresh_token = login_resp.json()["refresh_token"]

        response = client.post("/api/auth/refresh-token", json={"token": refresh_token})
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data


class TestDjangoSyncBehavior:
    """Verify Django user syncing behavior in detail."""

    def test_sync_creates_local_user_with_django_id(self, client, db_session):
        """Django user is synced to local DB with django_user_id set."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        mock_resp = {"token": "t", "user": {"id": 200, "username": "sync_test", "email": "sync@t.com"}}

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=mock_resp)):
            client.post("/api/auth/login", json={"username": "sync_test", "password": VALID_PASS})

        from app.repositories.user_repository import get_user_by_username
        user = get_user_by_username(db_session, "sync_test")
        assert user is not None
        assert user["django_user_id"] == "200"
        assert user["username"] == "sync_test"

    def test_same_django_user_logs_in_twice_no_duplicate(self, client, db_session):
        """Logging in twice as the same Django user doesn't create duplicate local users."""
        import app.core.config as config
        config.USER_AUTH_BACKEND = "django"

        mock_resp = {"token": "t", "user": {"id": 300, "username": "dup_check", "email": "dup@t.com"}}

        with patch("app.services.django_user_service.django_user_service.login", new=AsyncMock(return_value=mock_resp)):
            r1 = client.post("/api/auth/login", json={"username": "dup_check", "password": VALID_PASS})
            r2 = client.post("/api/auth/login", json={"username": "dup_check", "password": VALID_PASS})

        assert r1.status_code == 200
        assert r2.status_code == 200

        from app.repositories.user_repository import list_users
        users, total = list_users(db_session)
        dup_users = [u for u in users if u["username"] == "dup_check"]
        assert len(dup_users) == 1
