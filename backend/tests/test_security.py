import pytest
from datetime import datetime, timedelta
from jose import jwt
from app.core.security import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, decode_token, should_refresh_token,
)
from app.core.config import JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRE_SECONDS, JWT_REFRESH_THRESHOLD
from fastapi import HTTPException


class TestPasswordHashing:
    def test_hash_and_verify_password(self):
        password = "test_password_123"
        hashed = hash_password(password)
        assert hashed != password
        assert "$" in hashed
        salt, pw_hash = hashed.split("$", 1)
        assert len(salt) == 32
        assert len(pw_hash) == 64
        assert verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        hashed = hash_password("correct_password")
        assert verify_password("wrong_password", hashed) is False

    def test_verify_different_salts(self):
        h1 = hash_password("same_password")
        h2 = hash_password("same_password")
        assert h1 != h2
        assert verify_password("same_password", h1) is True
        assert verify_password("same_password", h2) is True


class TestJWTToken:
    def test_create_access_token(self):
        token = create_access_token("user_1", "testuser", "test@example.com", "user")
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        assert payload["user_id"] == "user_1"
        assert payload["username"] == "testuser"
        assert payload["email"] == "test@example.com"
        assert payload["role"] == "user"
        assert "exp" in payload
        assert "iat" in payload
        assert "refresh_exp" in payload

    def test_create_refresh_token(self):
        token = create_refresh_token("user_1")
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        assert payload["user_id"] == "user_1"
        assert payload["type"] == "refresh"
        assert "exp" in payload

    def test_decode_valid_token(self):
        token = create_access_token("user_1", "testuser", "test@example.com")
        payload = decode_token(token)
        assert payload["user_id"] == "user_1"

    def test_decode_invalid_token(self):
        with pytest.raises(HTTPException) as exc:
            decode_token("invalid_token_here")
        assert exc.value.status_code == 401

    def test_decode_expired_token(self):
        from jose import jwt as jose_jwt
        expired = jose_jwt.encode(
            {"user_id": "1", "exp": (datetime.utcnow() - timedelta(hours=1)).timestamp()},
            JWT_SECRET_KEY, algorithm=JWT_ALGORITHM,
        )
        with pytest.raises(HTTPException) as exc:
            decode_token(expired)
        assert exc.value.status_code == 401

    def test_should_refresh_token_false(self):
        token = create_access_token("user_1", "testuser", "test@example.com")
        assert should_refresh_token(token) is False

    def test_should_refresh_token_expired(self):
        assert should_refresh_token("invalid_token") is False
