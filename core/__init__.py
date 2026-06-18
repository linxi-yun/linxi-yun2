#from core.logger import root_logger
# root_logger.info(f"新用户注册：{username} (IDkkl: {user.id})")
# root_logger.warning(f"新用户注册：{username} (IDkkl: {user.id})")

# # main.py
# from fastapi import FastAPI
# from core.middleware import RequestTraceMiddleware
# from core.logger import root_logger

# app = FastAPI(title="RBAC 系统（生产版）")

# # 挂载中间件（放在最外层，第一个执行）
# app.add_middleware(RequestTraceMiddleware)

# # 挂载路由
# app.include_router(auth_router)
# app.include_router(user_router)

# @app.on_event("startup")
# async def startup():
#     root_logger.info("系统启动中...")
#     # ... 建表逻辑 ...
#     root_logger.info("系统启动完成")

# @app.get("/health")
# async def health_check():
#     """健康检查接口"""
#     return {"status": "ok", "timestamp": time.time()}