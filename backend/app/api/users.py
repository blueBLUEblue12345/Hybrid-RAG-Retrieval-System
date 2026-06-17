from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas import UserResponse, UserUpdateRequest, UserListResponse, RegisterRequest
from app.core.security import get_current_user, hash_password
from app.core.database import get_db
from app.repositories.user_repository import list_users, update_user, get_user_by_id, create_user, delete_user, get_user_by_username
from app.exceptions import ForbiddenError, NotFoundError, BadRequestError, ConflictError
import secrets

router = APIRouter()


@router.get("/", response_model=UserListResponse)
async def list_all_users(skip: int = 0, limit: int = 20, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.get("role") != "admin":
        raise ForbiddenError("需要管理员权限")
    users, total = list_users(db, skip, limit)
    return UserListResponse(users=[UserResponse(**u) for u in users], total=total)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.get("role") != "admin" and current_user.get("user_id") != user_id:
        raise ForbiddenError("无权访问")
    user = get_user_by_id(db, user_id)
    if not user:
        raise NotFoundError("用户不存在")
    return UserResponse(**user)


@router.post("/", response_model=UserResponse)
async def create_user_endpoint(req: RegisterRequest, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.get("role") != "admin":
        raise ForbiddenError("需要管理员权限")
    existing = get_user_by_username(db, req.username)
    if existing:
        raise ConflictError("用户名已存在")
    password_hash = hash_password(req.password)
    user_id = secrets.token_urlsafe(16)
    user = create_user(db, user_id, req.username, req.email, password_hash)
    if not user:
        raise ConflictError("邮箱已被注册")
    return UserResponse(**user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user_endpoint(user_id: str, req: UserUpdateRequest, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.get("role") != "admin":
        raise ForbiddenError("需要管理员权限")
    update_data = req.model_dump(exclude_unset=True)
    if not update_data:
        raise BadRequestError("无更新内容")
    user = update_user(db, user_id, **update_data)
    if not user:
        raise NotFoundError("用户不存在")
    return UserResponse(**user)


@router.delete("/{user_id}")
async def delete_user_endpoint(user_id: str, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.get("role") != "admin":
        raise ForbiddenError("需要管理员权限")
    if user_id == current_user.get("user_id"):
        raise BadRequestError("不能删除自己")
    if not delete_user(db, user_id):
        raise NotFoundError("用户不存在")
    return {"message": "用户已删除"}
