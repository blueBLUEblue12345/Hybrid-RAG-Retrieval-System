import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import (
    JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRE_SECONDS,
    JWT_REFRESH_EXPIRE_SECONDS, JWT_REFRESH_THRESHOLD
)

security = HTTPBearer()


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    pw_hash = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${pw_hash}"


def verify_password(password: str, stored: str) -> bool:
    salt, pw_hash = stored.split("$", 1)
    return hashlib.sha256((salt + password).encode()).hexdigest() == pw_hash


def create_access_token(user_id: str, username: str, email: str, role: str = "user") -> str:
    now = datetime.utcnow()
    payload = {
        "user_id": user_id,
        "username": username,
        "email": email,
        "role": role,
        "exp": now + timedelta(seconds=JWT_EXPIRE_SECONDS),
        "iat": now,
        "refresh_exp": (now + timedelta(seconds=JWT_REFRESH_EXPIRE_SECONDS)).timestamp(),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def create_refresh_token(user_id: str) -> str:
    now = datetime.utcnow()
    payload = {
        "user_id": user_id,
        "exp": now + timedelta(seconds=JWT_REFRESH_EXPIRE_SECONDS),
        "iat": now,
        "type": "refresh",
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的Token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    payload = decode_token(credentials.credentials)
    if payload.get("type") == "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="不能使用刷新Token访问此接口",
        )
    return payload


def should_refresh_token(token: str) -> bool:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        exp = payload.get("exp")
        if not exp:
            return False
        remaining = exp - datetime.utcnow().timestamp()
        return remaining < JWT_REFRESH_THRESHOLD
    except JWTError:
        return False
