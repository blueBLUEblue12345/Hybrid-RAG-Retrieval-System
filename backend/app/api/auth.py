from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas import LoginRequest, RegisterRequest, TokenResponse, RefreshRequest, UserMeResponse
from app.core.security import create_access_token, create_refresh_token, decode_token, get_current_user, hash_password, verify_password
from app.core.database import get_db
from app.repositories.user_repository import create_user, get_user_by_username, get_user_by_id, blacklist_token
from app.core import config as app_config
from app.services.django_user_service import authenticate_user as django_authenticate
from app.services.django_user_service import register_user as django_register
from app.exceptions import UnauthorizedError, ForbiddenError, ConflictError
import secrets
from datetime import datetime

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: Session = Depends(get_db)):
    if app_config.USER_AUTH_BACKEND == "django":
        user = await django_authenticate(db, req.username, req.password)
        if not user:
            raise UnauthorizedError("Django认证失败，请检查用户名或密码")
        if not user.get("is_active", True):
            raise ForbiddenError("账号已被禁用")
    else:
        user = get_user_by_username(db, req.username)
        if not user or not verify_password(req.password, user["password_hash"]):
            raise UnauthorizedError("用户名或密码错误")
        if not user.get("is_active", True):
            raise ForbiddenError("账号已被禁用")

    access_token = create_access_token(user["id"], user["username"], user["email"], user.get("role", "user"))
    refresh_token = create_refresh_token(user["id"])
    return TokenResponse(access_token=access_token, refresh_token=refresh_token, expires_in=app_config.JWT_EXPIRE_SECONDS)


@router.post("/register", response_model=TokenResponse)
async def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if app_config.USER_AUTH_BACKEND == "django":
        user = await django_register(db, req.username, req.email, req.password)
        if not user:
            raise ConflictError("Django注册失败，用户名或邮箱可能已存在")
        if not user.get("is_active", True):
            raise ForbiddenError("账号已被禁用")
    else:
        existing = get_user_by_username(db, req.username)
        if existing:
            raise ConflictError("用户名已存在")
        password_hash = hash_password(req.password)
        user_id = secrets.token_urlsafe(16)
        # 第一个注册用户自动设为管理员
        from app.repositories.user_repository import list_users
        _, total = list_users(db, 0, 1)
        role = "admin" if total == 0 else "user"
        user = create_user(db, user_id, req.username, req.email, password_hash, role=role)
        if not user:
            raise ConflictError("邮箱已被注册")

    access_token = create_access_token(user["id"], user["username"], user["email"], user.get("role", "user"))
    refresh_token = create_refresh_token(user["id"])
    return TokenResponse(access_token=access_token, refresh_token=refresh_token, expires_in=app_config.JWT_EXPIRE_SECONDS)


@router.post("/refresh-token", response_model=TokenResponse)
async def refresh_token_endpoint(req: RefreshRequest, db: Session = Depends(get_db)):
    payload = decode_token(req.token)
    if payload.get("type") != "refresh":
        raise UnauthorizedError("无效的刷新Token类型")
    user_id = payload.get("user_id")
    if not user_id:
        raise UnauthorizedError("无效的刷新Token")
    user = get_user_by_id(db, user_id)
    if not user:
        raise UnauthorizedError("用户不存在")
    jti = payload.get("jti")
    if jti:
        blacklist_token(db, jti, datetime.utcnow())
    access_token = create_access_token(user["id"], user["username"], user["email"], user.get("role", "user"))
    new_refresh_token = create_refresh_token(user["id"])
    return TokenResponse(access_token=access_token, refresh_token=new_refresh_token, expires_in=app_config.JWT_EXPIRE_SECONDS)


@router.get("/me", response_model=UserMeResponse)
async def get_me(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if app_config.USER_AUTH_BACKEND == "django":
        user = get_user_by_id(db, current_user["user_id"])
        if not user:
            raise UnauthorizedError("用户不存在")
        return {
            "user_id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "role": user.get("role", "user"),
            "django_user_id": user.get("django_user_id"),
        }
    return {
        "user_id": current_user["user_id"],
        "username": current_user["username"],
        "email": current_user["email"],
        "role": current_user.get("role", "user"),
    }
