from models import Product
from repository.base_repository import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

class ProductRepository(BaseRepository[Product]):
    def __init__(self):
        super().__init__(Product)

    async def get_by_name(self, session: AsyncSession, name: str) -> Product | None:
        stmt = select(Product).where(Product.name == name)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()