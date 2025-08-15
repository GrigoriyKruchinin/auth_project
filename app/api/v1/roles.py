from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.role import RoleCreate, RoleInDB, AccessRuleCreate, AccessRuleInDB
from app.schemas.user import UserInDB
from app.services.role_service import RoleService
from app.db.database import get_session
from app.core.deps import get_admin_user

router = APIRouter()


@router.post(
    "/",
    response_model=RoleInDB,
    summary="Создать новую роль",
    description="""
    Создаёт новую роль (например, `moderator`).
    
    - **Требуется**: Права `admin`.
    - **400**: Ошибка создания.
    """,
)
async def create_role(
    role: RoleCreate,
    current_user: UserInDB = Depends(get_admin_user),
    session: AsyncSession = Depends(get_session),
):
    role_service = RoleService(session)
    try:
        new_role = await role_service.create_role(role)
        return RoleInDB.model_validate(new_role)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not create role")


@router.post(
    "/access-rules",
    response_model=AccessRuleInDB,
    summary="Создать правило доступа",
    description="""
    Назначает права роли на конкретный бизнес-объект.
    
    - Пример: `admin` может удалять всех пользователей.
    - **Требуется**: Права `admin`.
    - **400**: Ошибка создания.
    """,
)
async def create_access_rule(
    rule: AccessRuleCreate,
    current_user: UserInDB = Depends(get_admin_user),
    session: AsyncSession = Depends(get_session),
):
    role_service = RoleService(session)
    try:
        new_rule = await role_service.create_access_rule(rule)
        return AccessRuleInDB.model_validate(new_rule)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not create access rule")
