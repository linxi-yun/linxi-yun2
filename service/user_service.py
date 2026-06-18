from models import User
from repository.user_repository import UserRepository

from security import hash_password
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import root_logger

class UserService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register(self, session: AsyncSession, username: str, password: str) -> User:
        existing = await self.user_repo.get_by_username(session, username)
        if existing:
            root_logger.error(f"用户名已存在：{username}")
            raise ValueError("用户名已存在")

        hashed = hash_password(password)
        new_user = User(username=username, hashed_password=hashed)
        users = await self.user_repo.create(session, new_user)
        root_logger.info(f"新用户注册：{username} (ID: {users.id})")
        # ✅ 注册成功后，往星河里扔一颗星星
        from events import UserRegisteredEvent, PostViewedEvent
        from events import event_bus
        from datetime import datetime
        await event_bus.publish(UserRegisteredEvent(
            user_id=users.id,
            username=users.username,
            created_at=users.created_at
        ))
         # 顺便往星河里扔个纸团
        await event_bus.publish(PostViewedEvent(
            user_id=users.id,
            post_id=users.id,
            post_title=users.username,
            viewed_at=datetime.utcnow()
        ))

        return users
    
    
    #登录校验
    async def authenticate(self, session: AsyncSession, username: str, password: str) -> User:
        """用户认证，失败直接抛出异常"""
        from security import verify_password
        user = await self.user_repo.get_by_username(session, username)
        if not user or not verify_password(password, user.hashed_password):
            root_logger.error(f"用户登录失败：{username}")
            raise ValueError("用户名或密码错误")
        root_logger.info(f"用户登录成功：{username}")
        return user

        

    async def list_users(self, session: AsyncSession, page: int = 1, page_size: int = 10, active_only: bool = False):
        skip = (page - 1) * page_size
        if active_only:
            return await self.user_repo.list_active(session, skip=skip, limit=page_size)
        root_logger.info("列出所有用户")
        return await self.user_repo.list(session, skip=skip, limit=page_size)

    async def get_user_id(self, session: AsyncSession, user_id: int):        
        user = await self.user_repo.get_by_id(session, user_id)
        if not user:
            root_logger.error(f"用户不存在{user_id}")
            raise ValueError("用户不存在")
        return user
    #修改用户信息（用户名、密码）
    async def list_update_user(self, session: AsyncSession, user_id: int, user_in):
        user = await self.user_repo.get_by_id(session, user_id)
        if not user:
            root_logger.error(f"用户不存在：{user_id}")
            raise ValueError("用户不存在")
        existing = await self.user_repo.get_by_username(session, user_in.username)
        if existing:
            root_logger.error(f"用户名已存在：{user_in.username}")
            raise ValueError("用户名已存在")    
        if user_in.username:
            user.username = user_in.username
        if user_in.password:
            user.hashed_password = hash_password(user_in.password)
        root_logger.info(f"用户信息已更新：{user_id}")
        return await self.user_repo.update(session, user)
    
    #删除用户（软删除）
    async def user_delete(self, session: AsyncSession, user_id: int):
        user = await self.user_repo.get_by_id(session, user_id)
        if not user:
            root_logger.error(f"用户不存在：{user_id}")
            raise ValueError("用户不存在")
        root_logger.info(f"用户被删除：{user_id}")
        return await self.user_repo.delete(session, user_id)
    
    