# 🧱 文件五：events/__init__.py — 导出

from events.event_bus import event_bus
from events.subscribers import start_all_listeners
from events.health import check_event_bus_health
from events.event_types import UserRegisteredEvent, PostViewedEvent, MemberCreatedEvent

#🔧 在 main.py 中挂载星河

# ```python
# from events import start_all_listeners, event_bus

# @app.on_event("startup")
# async def startup():
#     # 建表逻辑...
#     start_all_listeners()
#     logger.info("🌟 星河已启动")

# @app.on_event("shutdown")
# async def shutdown():
#     event_bus.shutdown()
#     logger.info("👋 星河已关闭")
# `````