from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.user import UserInDB
from app.services.role_service import RoleService
from app.core.deps import get_current_user
from app.db.database import get_session

router = APIRouter()

BUSINESS_ELEMENTS = {
    "users": 1,
    "products": 2,
    "orders": 3,
    "access_rules": 4,
}


@router.get(
    "/business-objects",
    summary="Получить список бизнес-объектов",
    description="Возвращает имена всех поддерживаемых бизнес-объектов для RBAC.",
)
async def get_mock_business_objects():
    return {"objects": list(BUSINESS_ELEMENTS.keys())}


@router.get(
    "/users",
    summary="Просмотр всех пользователей",
    description="""
    Доступ к списку всех пользователей.
    
    - **Требуется**: Право `read_all_permission` для объекта `users`.
    - **403**: Нет прав.
    """,
)
async def get_users(
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    role_service = RoleService(session)
    has_access = await role_service.check_access(
        role_id=current_user.role_id,
        element_id=BUSINESS_ELEMENTS["users"],
        permission="read_all_permission",
    )
    if not has_access:
        raise HTTPException(403, "Доступ к списку пользователей запрещён")
    return {"users": ["user1", "user2", "admin"]}


@router.get(
    "/products",
    summary="Просмотр товаров",
    description="""
    Доступ к списку товаров.
    
    - **Требуется**: Право `read_permission` для `products`.
    - **403**: Нет прав.
    """,
)
async def get_products(
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    role_service = RoleService(session)
    has_access = await role_service.check_access(
        role_id=current_user.role_id,
        element_id=BUSINESS_ELEMENTS["products"],
        permission="read_permission",
    )
    if not has_access:
        raise HTTPException(403, "Нет доступа к товарам")
    return {"products": ["laptop", "phone"]}


@router.get(
    "/orders",
    summary="Просмотр своих заказов",
    description="""
    Возвращает только заказы текущего пользователя.
    
    - **Требуется**: Право `read_permission` для `orders`.
    - **403**: Нет прав.
    """,
)
async def get_orders(
    current_user: UserInDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    role_service = RoleService(session)
    has_read_own = await role_service.check_access(
        role_id=current_user.role_id,
        element_id=BUSINESS_ELEMENTS["orders"],
        permission="read_permission",
    )
    if not has_read_own:
        raise HTTPException(403, "Нет доступа к заказам")
    return {"orders": [f"order_{current_user.id}_1", f"order_{current_user.id}_2"]}
