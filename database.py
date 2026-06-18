from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

engine = create_async_engine(settings.database_url, echo=False)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db():
    async with async_session() as session:
        yield session








# #3. 数据库会话（database.py）


# from config import settings

# from sqlmodel import create_engine
# from sqlmodel.ext.asyncio.session import AsyncSession
# from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession as SASession
# from sqlalchemy.orm import sessionmaker



# # 异步引擎
# async_engine = create_async_engine(settings.database_url, echo=False)

# async def get_async_session():
#     async_session = sessionmaker(
#         async_engine, class_=AsyncSession, expire_on_commit=False
#     )
#     async with async_session() as session:
#         yield session

# # 如果你要暴露 get_db 依赖
# get_db = get_async_session

