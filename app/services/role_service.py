from typing import List, Optional
from app.db.models.role import Role
from app.repos.role_repo import RoleRepository
from app.schemas.role import RoleCreate, AccessRuleCreate
from app.db.models.access_rule import AccessRule


class RoleService:
    def __init__(self, session):
        self.repository = RoleRepository(session)

    async def create_role(self, role_create: RoleCreate) -> Role:
        return await self.repository.create(**role_create.model_dump())

    async def create_access_rule(self, rule_create: AccessRuleCreate) -> AccessRule:
        return await self.repository.create(**rule_create.model_dump())

    async def check_access(
        self, role_id: int, element_id: int, permission: str
    ) -> bool:
        rules = await self.repository.get_access_rules_by_role(role_id)
        for rule in rules:
            if rule.element_id == element_id:
                return getattr(rule, permission, False)
        return False

    async def get_all(self, limit: int = 100, offset: int = 0) -> List[Role]:
        return await self.repository.get_all(limit=limit, offset=offset)

    async def get_all_access_rules(
        self, limit: int = 100, offset: int = 0
    ) -> List[AccessRule]:
        return await self.repository.get_all_access_rules(limit=limit, offset=offset)

    async def get(self, role_id: int) -> Optional[Role]:
        return await self.repository.get(role_id)
