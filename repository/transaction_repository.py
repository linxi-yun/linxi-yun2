from models import Transaction
from repository.base_repository import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

class TransactionRepository(BaseRepository[Transaction]):
    def __init__(self):
        super().__init__(Transaction)

    async def list_by_member(self, session: AsyncSession, member_id: int, skip: int = 0, limit: int = 100):
        stmt = select(Transaction).where(Transaction.member_id == member_id).offset(skip).limit(limit)
        result = await session.execute(stmt)
        return result.scalars().all()