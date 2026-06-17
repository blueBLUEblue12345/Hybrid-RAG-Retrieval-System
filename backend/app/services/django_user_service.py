from typing import Optional, Dict
import httpx
import secrets
from app.core import config as app_config
from app.repositories.user_repository import (
    create_user, get_user_by_username, get_user_by_id, update_user
)
from app.core.security import hash_password, verify_password
from sqlalchemy.orm import Session


class DjangoUserService:
    def __init__(self):
        self.base_url = app_config.DJANGO_USER_SERVICE_URL.rstrip("/")
        self.api_key = app_config.DJANGO_API_KEY

    def _headers(self, token: Optional[str] = None) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        if token:
            headers["Authorization"] = f"Bearer {token}"
        return headers

    async def login(self, username: str, password: str) -> Optional[Dict]:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{self.base_url}/api/auth/login/",
                    json={"username": username, "password": password},
                    headers=self._headers(),
                )
                if resp.status_code == 200:
                    return resp.json()
                return None
        except Exception:
            return None

    async def verify_token(self, token: str) -> Optional[Dict]:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"{self.base_url}/api/users/me/",
                    headers={**self._headers(), "Authorization": f"Token {token}"},
                )
                if resp.status_code == 200:
                    return resp.json()
                return None
        except Exception:
            return None

    def get_user_info(self, token: str) -> Optional[Dict]:
        import asyncio
        try:
            loop = asyncio.get_event_loop()
            return loop.run_until_complete(self.verify_token(token))
        except Exception:
            return None

    async def register(self, username: str, email: str, password: str) -> Optional[Dict]:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{self.base_url}/api/auth/register/",
                    json={"username": username, "email": email, "password": password, "password_confirm": password},
                    headers=self._headers(),
                )
                if resp.status_code in (200, 201):
                    return resp.json()
                return None
        except Exception:
            return None

    async def sync_user_to_local(self, db: Session, user_data: Dict) -> Optional[Dict]:
        django_user_id = str(user_data.get("id"))
        username = user_data.get("username", "")
        email = user_data.get("email", "")

        existing = get_user_by_username(db, username)
        if existing:
            if existing.get("django_user_id") != django_user_id:
                update_user(db, existing["id"], django_user_id=django_user_id)
            if "is_active" in user_data:
                update_user(db, existing["id"], is_active=bool(user_data["is_active"]))
            return get_user_by_id(db, existing["id"])

        local_user_id = secrets.token_urlsafe(16)
        password_hash = hash_password(secrets.token_urlsafe(32))
        user = create_user(db, local_user_id, username, email, password_hash, role="user")
        if user and "is_active" in user_data:
            update_user(db, local_user_id, is_active=bool(user_data["is_active"]))
            user = get_user_by_id(db, local_user_id)
        if user:
            update_user(db, local_user_id, django_user_id=django_user_id)
            user = get_user_by_id(db, local_user_id)
        return user


django_user_service = DjangoUserService()


async def authenticate_user(db: Session, username: str, password: str) -> Optional[Dict]:
    if app_config.USER_AUTH_BACKEND == "django":
        django_resp = await django_user_service.login(username, password)
        if not django_resp:
            return None
        user_data = django_resp.get("user", django_resp)
        local_user = await django_user_service.sync_user_to_local(db, user_data)
        return local_user
    else:
        user = get_user_by_username(db, username)
        if not user or not verify_password(password, user["password_hash"]):
            return None
        return user


async def verify_user_token(db: Session, token: str) -> Optional[Dict]:
    if app_config.USER_AUTH_BACKEND == "django":
        return await django_user_service.verify_token(token)
    return None


async def register_user(db: Session, username: str, email: str, password: str) -> Optional[Dict]:
    if app_config.USER_AUTH_BACKEND == "django":
        django_resp = await django_user_service.register(username, email, password)
        if not django_resp:
            return None
        user_data = django_resp.get("user", django_resp)
        return await django_user_service.sync_user_to_local(db, user_data)
    return None
