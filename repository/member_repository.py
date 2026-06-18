from models import Member
from repository.base_repository import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

class MemberRepository(BaseRepository[Member]):
    def __init__(self):
        super().__init__(Member)

    async def get_by_phone(self, session: AsyncSession, phone: str) -> Optional[Member]:
        """按手机号精确查找"""
        stmt = select(Member).where(Member.phone == phone)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    # ✅ 新增：按手机号模糊搜索，支持分页
    async def search_by_phone(self, session: AsyncSession, phone: str, skip: int = 0, limit: int = 100):
        stmt = select(Member).where(Member.phone.contains(phone)).offset(skip).limit(limit)
        result = await session.execute(stmt)
        return result.scalars().all()