from datetime import datetime
from typing import Optional
from app.repos.token_blacklist_repo import TokenBlacklistRepository
from app.repos.user_repo import UserRepository
from app.core.security import (
    decode_access_token,
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from app.schemas.auth import Token
from app.db.models.user import User


class AuthService:
    def __init__(self, session):
        self.user_repo = UserRepository(session)
        self.blacklist_repo = TokenBlacklistRepository(session)

    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        user = await self.user_repo.get_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        if not user.is_active:
            return None
        return user

    async def login(self, email: str, password: str) -> Optional[Token]:
        user = await self.authenticate_user(email, password)
        if not user:
            return None

        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return Token(
            access_token=access_token, refresh_token=refresh_token, token_type="bearer"
        )

    async def refresh_token(self, refresh_token: str) -> Optional[Token]:
        payload = decode_refresh_token(refresh_token)
        if not payload:
            return None

        user_id = int(payload.get("sub"))
        user = await self.user_repo.get(user_id)
        if not user or not user.is_active:
            return None

        new_access_token = create_access_token(data={"sub": str(user.id)})
        new_refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return Token(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
        )

    @staticmethod
    def get_password_hash(password: str) -> str:
        return get_password_hash(password)

    async def logout(self, token: str) -> bool:
        payload = decode_access_token(token)
        if not payload:
            return False

        jti = payload.get("jti")
        exp = datetime.fromtimestamp(payload.get("exp"))

        # Проверим, не в чёрном списке ли уже
        if await self.blacklist_repo.is_blacklisted(jti):
            return True

        # Добавляем в чёрный список
        await self.blacklist_repo.create(
            jti=jti, user_id=int(payload.get("sub")), expires_at=exp
        )
        return True
