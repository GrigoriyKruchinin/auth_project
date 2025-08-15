from app.db.models.token_blacklist import TokenBlacklist
from app.repos.abstract_repository import AbstractRepository


class TokenBlacklistRepository(AbstractRepository[TokenBlacklist]):
    def __init__(self, session):
        super().__init__(session, TokenBlacklist)

    async def is_blacklisted(self, jti: str) -> bool:
        token = await self.get_by_field("jti", jti)
        return token is not None
