from typing import Optional
from app.db.models.user import User
from app.repos.abstract_repository import AbstractRepository
from app.core.security import get_password_hash


class UserRepository(AbstractRepository[User]):
    def __init__(self, session):
        super().__init__(session, User)

    async def get_by_email(self, email: str) -> Optional[User]:
        return await self.get_by_field("email", email)

    async def create_user(self, user_data: dict) -> User:
        if "password" in user_data:
            user_data["hashed_password"] = get_password_hash(user_data.pop("password"))
        return await self.create(**user_data)
