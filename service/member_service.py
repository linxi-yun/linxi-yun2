from models import Member, Transaction
from repository.member_repository import MemberRepository
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import root_logger

class MemberService:
    def __init__(self, member_repo: MemberRepository):
        self.member_repo = member_repo

    async def create_member(self, session: AsyncSession, name: str, phone: str, initial_balance: float = 0.0) -> Member:
        existing = await self.member_repo.get_by_phone(session, phone)
        if existing:
            root_logger.error(f"手机号已存在")
            raise ValueError("手机号已存在")
        member = Member(name=name, phone=phone, balance=initial_balance)
        await self.member_repo.create(session, member)
        if initial_balance > 0:
            transaction = Transaction(
                member_id=member.id,
                type="recharge",
                amount=initial_balance,
                description=f"开卡充值 {initial_balance} 元"
            )
            session.add(transaction)
            await session.flush()
        from events import event_bus
        from events.event_types import MemberCreatedEvent
        await event_bus.publish(MemberCreatedEvent(
            member_id=member.id,
            name=member.name,
            phone=member.phone
        ))
        return member

    async def get_member(self, session: AsyncSession, member_id: int) -> Member:
        member = await self.member_repo.get_by_id(session, member_id)
        if not member:
            root_logger.error(f"会员不存在")
            raise ValueError("会员不存在")
        return member

    async def list_members(self, session: AsyncSession, page: int = 1, page_size: int = 10, phone: str = None):
        skip = (page - 1) * page_size
        if phone:
            return await self.member_repo.search_by_phone(session, phone, skip=skip, limit=page_size)
        return await self.member_repo.list(session, skip=skip, limit=page_size)

    async def update_member(self, session: AsyncSession, member_id: int, data: dict):
        if not data:
            root_logger.error(f"没有要更新的字段")
            raise ValueError("没有要更新的字段")
        
        member = await self.member_repo.get_by_id(session, member_id)
        if not member:
            root_logger.error(f"会员不存在")
            raise ValueError("会员不存在")
        
        # ✅ 如果传了新手机号，检查是否和别的会员重复（排除自己）
        if "phone" in data and data["phone"] != member.phone:
            existing = await self.member_repo.get_by_phone(session, data["phone"])
            if existing:
                root_logger.error(f"手机号已存在")
                raise ValueError("手机号已存在")
        
        for key, value in data.items():
            setattr(member, key, value)
        
        await self.member_repo.update(session, member)
        return member

    async def delete_member(self, session: AsyncSession, member_id: int):
        member = await self.member_repo.get_by_id(session, member_id)
        if not member:
            root_logger.error(f"会员不存在")
            raise ValueError("会员不存在")
        await self.member_repo.delete(session, member_id)
        return member