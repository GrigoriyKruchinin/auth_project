from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.auth import Token, RefreshTokenRequest
from app.services.auth_service import AuthService
from app.db.database import get_session
from app.core.deps import get_current_user
from app.schemas.user import UserInDB
from app.core.deps import oauth2_scheme

router = APIRouter()


@router.post(
    "/login",
    response_model=Token,
    summary="Вход в систему",
    description="""
    Аутентифицирует пользователя и возвращает:
    - `access_token` (15 мин)
    - `refresh_token` (7 дней)
    
    Используйте email в поле `username` (в соотвествии с стандартом OAuth).
    
    - **401**: Неверные учётные данные или неактивный аккаунт.
    """,
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session),
):
    auth_service = AuthService(session)
    token = await auth_service.login(
        email=form_data.username, password=form_data.password
    )
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials or inactive user",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token


@router.post(
    "/refresh",
    response_model=Token,
    summary="Обновить access токен",
    description="""
    Генерирует новый `access_token` с помощью `refresh_token`.
    
    - **401**: Неверный или просроченный refresh токен.
    """,
)
async def refresh_token(
    request: RefreshTokenRequest, session: AsyncSession = Depends(get_session)
):
    auth_service = AuthService(session)
    token = await auth_service.refresh_token(request.refresh_token)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    return token


@router.post(
    "/logout",
    summary="Выход из системы",
    description="""
    Добавляет текущий access токен в чёрный список.
    
    После этого токен нельзя использовать.
    
    - **Требуется**: Действующий Bearer-токен.
    - **400**: Ошибка добавления в чёрный список.
    """,
)
async def logout(
    token: str = Depends(oauth2_scheme),
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    auth_service = AuthService(session)
    success = await auth_service.logout(token)
    if not success:
        raise HTTPException(status_code=400, detail="Logout failed")
    return {"message": "Logged out successfully"}
