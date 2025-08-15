from typing import Optional, List
from app.db.models.user import User
from app.repos.user_repo import UserRepository
from app.services.auth_service import AuthService
from app.schemas.user import UserCreate, UserUpdate, UserUpdateRole
from app.services.role_service import RoleService


class UserService:
    def __init__(self, session):
        self.repository = UserRepository(session)
        self.auth_service = AuthService(session)
        self.role_service = RoleService(session)

    async def register_user(self, user_create: UserCreate) -> Optional[User]:
        if user_create.password != user_create.password_confirm:
            return None

        existing_user = await self.repository.get_by_email(user_create.email)
        if existing_user:
            return None

        user_data = user_create.model_dump(exclude={"password_confirm"})
        user_data["hashed_password"] = self.auth_service.get_password_hash(
            user_data.pop("password")
        )
        user_data["role_id"] = user_data.get("role_id", 2)  # default role

        return await self.repository.create_user(user_data)

    async def get_active_user_by_id(self, user_id: int) -> Optional[User]:
        user = await self.repository.get(user_id)
        if not user or not user.is_active:
            return None
        return user

    async def get_all(self, limit: int = 100, offset: int = 0) -> List[User]:
        return await self.repository.get_all(limit=limit, offset=offset)

    async def update_user(
        self, user_id: int, user_update: UserUpdate, current_user_id: int
    ) -> Optional[User]:
        # Проверяем, что запрос от самого пользователя или админа (role_id=1)
        current_user = await self.get_active_user_by_id(current_user_id)
        if not current_user or (
            current_user_id != user_id and current_user.role_id != 1
        ):
            return None

        update_data = user_update.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["hashed_password"] = self.auth_service.get_password_hash(
                update_data.pop("password")
            )

        return await self.repository.update(user_id, **update_data)

    async def update_user_role(
        self, user_id: int, role_update: UserUpdateRole
    ) -> Optional[User]:
        # Проверяем, что роль существует
        role = await self.role_service.get(role_update.role_id)
        if not role:
            return None
        return await self.repository.update(user_id, role_id=role_update.role_id)

    async def soft_delete_user(self, user_id: int, current_user_id: int) -> bool:
        # Проверяем, что запрос от самого пользователя или админа
        current_user = await self.get_active_user_by_id(current_user_id)
        if not current_user or (
            current_user_id != user_id and current_user.role_id != 1
        ):
            return False

        user = await self.repository.update(user_id, is_active=False)
        return user is not None
