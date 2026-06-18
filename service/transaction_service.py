from models import Transaction, Member
from repository.transaction_repository import TransactionRepository
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import root_logger

class TransactionService:
    def __init__(self, transaction_repo: TransactionRepository):
        self.transaction_repo = transaction_repo

    async def create_transaction(self, session: AsyncSession, member_id: int, type: str, amount: float, description: str = None) -> Transaction:
        # 检查会员是否存在（需要注入 MemberRepository，这里简化，你可以自行注入）
        from repository.member_repository import MemberRepository
        member_repo = MemberRepository()
        member = await member_repo.get_by_id(session, member_id)
        if not member:
            root_logger.error(f"会员不存在：{member_id}")
            raise ValueError("会员不存在")

        transaction = Transaction(member_id=member_id, type=type, amount=amount, description=description)
        await self.transaction_repo.create(session, transaction)
        # ✅ 注册成功后，往星河里扔一颗星星
        from events import MemberCreatedEvent
        from events import event_bus
        from datetime import datetime
         # 顺便往星河里扔个纸团
        await event_bus.publish(MemberCreatedEvent(
            member_id=member.id,
            name=member.name,
            phone=transaction
        ))
        return transaction

    async def get_transaction(self, session: AsyncSession, transaction_id: int) -> Transaction:
        transaction = await self.transaction_repo.get_by_id(session, transaction_id)
        if not transaction:
            root_logger.error(f"消费记录不存在：{transaction}")
            raise ValueError("消费记录不存在")
        return transaction

    async def list_transactions(self, session: AsyncSession, member_id: int = None, page: int = 1, page_size: int = 10):
        skip = (page - 1) * page_size
        if member_id:
            return await self.transaction_repo.list_by_member(session, member_id, skip=skip, limit=page_size)
        return await self.transaction_repo.list(session, skip=skip, limit=page_size)

    async def delete_transaction(self, session: AsyncSession, transaction_id: int):
        transaction = await self.transaction_repo.get_by_id(session, transaction_id)
        if not transaction:
            root_logger.error(f"消费记录不存在：{transaction}")
            raise ValueError("消费记录不存在")
        await self.transaction_repo.delete(session, transaction_id)
        return transaction