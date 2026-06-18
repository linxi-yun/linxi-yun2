# 🧱 文件四：events/health.py — 健康检查

from events.event_bus import event_bus

async def check_event_bus_health() -> dict:
    return event_bus.get_health_status()