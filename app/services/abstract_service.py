from abc import ABC
from typing import Generic, TypeVar, Optional, List
from app.repos.abstract_repository import AbstractRepository

T = TypeVar("T")
R = TypeVar("R", bound=AbstractRepository)


class AbstractService(ABC, Generic[T, R]):
    def __init__(self, repository: R):
        self.repository = repository

    async def create(self, **kwargs) -> T:
        return await self.repository.create(**kwargs)

    async def get(self, id: int) -> Optional[T]:
        return await self.repository.get(id)

    async def get_all(self, limit: int = 100, offset: int = 0) -> List[T]:
        return await self.repository.get_all(limit=limit, offset=offset)

    async def update(self, id: int, **kwargs) -> Optional[T]:
        return await self.repository.update(id, **kwargs)

    async def delete(self, id: int) -> bool:
        return await self.repository.delete(id)
