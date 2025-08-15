from app.db.models.business_element import BusinessElement
from app.repos.abstract_repository import AbstractRepository


class BusinessElementRepository(AbstractRepository[BusinessElement]):
    def __init__(self, session):
        super().__init__(session, BusinessElement)
