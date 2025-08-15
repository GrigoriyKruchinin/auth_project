from typing import List
from sqlalchemy import select
from app.db.models.role import Role
from app.db.models.access_rule import AccessRule
from app.repos.abstract_repository import AbstractRepository


class RoleRepository(AbstractRepository[Role]):
    def __init__(self, session):
        super().__init__(session, Role)

    async def get_access_rules_by_role(self, role_id: int) -> List[AccessRule]:
        query = select(AccessRule).where(AccessRule.role_id == role_id)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_all_access_rules(
        self, limit: int = 100, offset: int = 0
    ) -> List[AccessRule]:
        query = select(AccessRule).limit(limit).offset(offset)
        result = await self.session.execute(query)
        return result.scalars().all()
