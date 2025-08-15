from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.user import UserCreate, UserUpdate, UserInDB
from app.services.user_service import UserService
from app.db.database import get_session
from app.core.deps import get_current_user

router = APIRouter()


@router.post(
    "/register",
    response_model=UserInDB,
    summary="Регистрация нового пользователя",
    description="""
    Создаёт нового пользователя с ролью по умолчанию (`user`).
    
    - **400**: Ошибка регистрации (например, email уже занят).
    """,
)
async def register(user: UserCreate, session: AsyncSession = Depends(get_session)):
    user_service = UserService(session)
    new_user = await user_service.register_user(user)
    if not new_user:
        raise HTTPException(status_code=400, detail="Cannot register user")
    return UserInDB.model_validate(new_user)


@router.put(
    "/me",
    response_model=UserInDB,
    summary="Обновить свой профиль",
    description="""
    Позволяет пользователю обновить свои данные (ФИО, email и т.п.).
    
    - **Требуется**: Активная сессия.
    - **403**: Ошибка обновления.
    """,
)
async def update_user(
    user_update: UserUpdate,
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    user_service = UserService(session)
    updated_user = await user_service.update_user(
        current_user.id, user_update, current_user.id
    )
    if not updated_user:
        raise HTTPException(status_code=403, detail="Cannot update user")
    return UserInDB.model_validate(updated_user)


@router.delete(
    "/me",
    summary="Удалить свой аккаунт",
    description="""
    Помечает аккаунт как удалённый (soft delete).
    
    - Все сессии и токены аннулируются.
    - **Требуется**: Активная сессия.
    - **403**: Ошибка удаления.
    """,
)
async def delete_user(
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    user_service = UserService(session)
    success = await user_service.soft_delete_user(current_user.id, current_user.id)
    if not success:
        raise HTTPException(status_code=403, detail="Cannot delete user")
    return {"message": "User deleted successfully"}
