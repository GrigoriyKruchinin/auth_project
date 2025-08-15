from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.user import UserInDB, UserUpdateRole
from app.schemas.role import RoleInDB, AccessRuleInDB
from app.services.user_service import UserService
from app.services.role_service import RoleService
from app.db.database import get_session
from app.core.deps import get_current_user

router = APIRouter()


@router.get(
    "/roles",
    response_model=List[RoleInDB],
    summary="Получить все роли",
    description="""
    Возвращает список всех доступных ролей в системе.
    
    - **Доступ**: Любой авторизованный пользователь.
    - **Назначение**: Отладка и демонстрация структуры RBAC.
    - Только для разработки. Не использовать в продакшене.
    """,
)
async def get_roles(
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    role_service = RoleService(session)
    roles = await role_service.get_all()
    return [RoleInDB.model_validate(role) for role in roles]


@router.get(
    "/access-rules",
    response_model=List[AccessRuleInDB],
    summary="Получить все правила доступа",
    description="""
    Возвращает полный список правил доступа (RBAC) между ролями и объектами.
    
    - **Доступ**: Любой авторизованный пользователь.
    - **Назначение**: Просмотр конфигурации прав.
    - Только для разработки.
    """,
)
async def get_access_rules(
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    role_service = RoleService(session)
    rules = await role_service.get_all_access_rules()
    return [AccessRuleInDB.model_validate(rule) for rule in rules]


@router.get(
    "/users",
    response_model=List[UserInDB],
    summary="Получить всех пользователей",
    description="""
    Возвращает список всех активных пользователей.
    
    - **Доступ**: Любой авторизованный пользователь.
    - **Назначение**: Демонстрация данных.
    - В продакшене требует права `read_all` на `users`.
    """,
)
async def get_users(
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    user_service = UserService(session)
    users = await user_service.get_all()
    return [UserInDB.model_validate(user) for user in users]


@router.put(
    "/users/{user_id}/role",
    response_model=UserInDB,
    summary="Изменить роль пользователя",
    description="""
    Изменяет роль указанного пользователя.
    
    - **Параметры**:
        - `user_id`: ID пользователя.
        - `role_id`: Новая роль.
    - **Доступ**: Любой авторизованный (в демо).
    - В реальности — только `admin`.
    """,
)
async def update_user_role(
    user_id: int,
    role_update: UserUpdateRole,
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    user_service = UserService(session)
    user = await user_service.get_active_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    updated_user = await user_service.update_user_role(user_id, role_update)
    if not updated_user:
        raise HTTPException(status_code=400, detail="Cannot update role")
    return UserInDB.model_validate(updated_user)
