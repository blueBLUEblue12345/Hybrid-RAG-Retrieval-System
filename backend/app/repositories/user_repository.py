from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.models import User, TokenBlacklist


def _user_to_dict(user: User) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "password_hash": user.password_hash,
        "role": user.role,
        "is_active": user.is_active,
        "django_user_id": user.django_user_id,
        "created_at": user.created_at.isoformat() if user.created_at else "",
    }


def create_user(db: Session, user_id: str, username: str, email: str, password_hash: str, role: str = "user") -> Optional[dict]:
    user = User(id=user_id, username=username, email=email, password_hash=password_hash, role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_to_dict(user)


def get_user_by_username(db: Session, username: str) -> Optional[dict]:
    user = db.query(User).filter(User.username == username).first()
    return _user_to_dict(user) if user else None


def get_user_by_id(db: Session, user_id: str) -> Optional[dict]:
    user = db.query(User).filter(User.id == user_id).first()
    return _user_to_dict(user) if user else None


def list_users(db: Session, skip: int = 0, limit: int = 20) -> tuple:
    total = db.query(User).count()
    users = db.query(User).order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    return [_user_to_dict(u) for u in users], total


def update_user(db: Session, user_id: str, **kwargs) -> Optional[dict]:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None
    for k, v in kwargs.items():
        if hasattr(user, k):
            setattr(user, k, v)
    db.commit()
    db.refresh(user)
    return _user_to_dict(user)


def delete_user(db: Session, user_id: str) -> bool:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False
    db.delete(user)
    db.commit()
    return True


def blacklist_token(db: Session, jti: str, expires_at: datetime):
    token = TokenBlacklist(jti=jti, expires_at=expires_at)
    db.add(token)
    db.commit()


def is_token_blacklisted(db: Session, jti: str) -> bool:
    return db.query(TokenBlacklist).filter(TokenBlacklist.jti == jti).first() is not None
