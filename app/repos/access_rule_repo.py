from sqlalchemy import select
from app.db.models.access_rule import AccessRule
from app.repos.abstract_repository import AbstractRepository


class AccessRuleRepository(AbstractRepository[AccessRule]):
    def __init__(self, session):
        super().__init__(session, AccessRule)

    async def get_by_role_and_element(self, role_id: int, element_id: int):
        result = await self.session.execute(
            select(self.model).where(
                (self.model.role_id == role_id) & (self.model.element_id == element_id)
            )
        )
        return result.scalars().first()
