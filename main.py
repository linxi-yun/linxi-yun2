
from fastapi import FastAPI
from sqlmodel import SQLModel
from database import engine
from routers.auth_router import router as auth_router
from routers.user_router import router as user_router
from models import User
from security import hash_password

# main.py

from core.middleware import RequestTraceMiddleware
from core.logger import root_logger
import time

app = FastAPI(
    title="linxi-yun2 基础模块",
    description="""
## 功能概述
- **用户认证**: JWT 登录/注册
- **RBAC 权限**: 用户管理
- **事件驱动**: 内置 EventBus 解耦内部模块
- **定时任务**: 每日自动分析用户画像
- **健康检查**: `/health` 接口返回所有服务状态
""",
    version="1.0.0",
    contact={
        "name": "林晞 (Linxi Yun)",
        "url": "https://github.com/linxi-yun",
        "微信": "13803183230"
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT"
    }
)

# 挂载中间件（放在最外层，第一个执行）
app.add_middleware(RequestTraceMiddleware)

# 挂载路由
app.include_router(auth_router)
app.include_router(user_router)

from routers import member_router
app.include_router(member_router.router)

from routers import product_router, transaction_router
app.include_router(product_router.router)
app.include_router(transaction_router.router)

from events import start_all_listeners, event_bus

#系统启动
@app.on_event("startup")
async def startup():
    root_logger.info("系统启动中...")
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    

    #星河画像启动任务----------------------------------
    from scheduler import start_scheduler
    start_all_listeners()
    start_scheduler()  # ✅ 启动定时任务
    root_logger.info("🌟 星河 + 定时任务已启动")
    #--------------------------------------------

    from database import async_session
    async with async_session() as db:
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.username == "admin"))
        if not result.scalar_one_or_none():
            user = User(username="admin", hashed_password=hash_password("admin123"))
            db.add(user)
            await db.commit()
    root_logger.info("系统启动完成")

from events.health import check_event_bus_health
from sqlalchemy import select
@app.get("/health")
async def health_check():
    try:
        # 检查数据库连接是否正常
        from database import async_session
        async with async_session() as session:
            await session.execute(select(1))
        database_status = "connected"
    except Exception as e:
        database_status = str(e)

    try:
        # 检查星河是否正常
        event_bus_health = await check_event_bus_health()
    except Exception as e:
        event_bus_health = {"status": "error", "detail": str(e)}
    
    
    # 整体判断
    overall = "ok" if database_status == "connected" and event_bus_health.get("status") == "ok" else "degraded"
    
    return {
        "status": overall,
        "database": database_status,
        "event_bus": event_bus_health,
        "timestamp": time.time()
    }
    
@app.on_event("shutdown")
async def shutdown():
    event_bus.shutdown()
    root_logger.info("👋 星河已关闭")
        
    


    