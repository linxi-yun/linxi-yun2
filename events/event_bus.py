# 🧱 events/event_bus.py — 纯内存生产级星河

import json
import uuid
import threading
import time
import logging
from datetime import datetime
from typing import Callable, Dict, List, Any

logger = logging.getLogger("event_bus")

class EventBus:
    """生产级纯内存事件总线（不依赖 RabbitMQ）"""

    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._event_log: List[dict] = []
        self._dead_letter: List[dict] = []
        self._max_retries = 3
        self._flush_thread = None
        self._running = False
        self._start_background_flush()

    # ==================== 订阅 ====================

    def subscribe(self, event_type: str, handler: Callable):
        """订阅某种类型的纸团"""
        #先看登记表里有没有这个消息类型
        if event_type not in self._handlers:
            self._handlers[event_type] = []#没有就新建一栏
        self._handlers[event_type].append(handler)# 把消息处理函数加到对应分类下
        logger.info(f"📋 订阅成功: {event_type} -> {handler.__name__}")

    # ==================== 发布 ====================

    async def publish(self, event: Any):
        """发布纸团到星河"""
        event_type = type(event).__name__

        if not hasattr(event, "event_id") or not event.event_id:
            event.event_id = str(uuid.uuid4())

        # ✅ 构建事件记录时，手动将 datetime 转为字符串
        event_record = {
            "event_id": event.event_id,
            "event_type": event_type,
            "data": event.model_dump(mode='json'),
            "timestamp": datetime.utcnow().isoformat(),  # ← 这里直接转为字符串
            "status": "pending"
        }

        self._event_log.append(event_record)

        handlers = self._handlers.get(event_type, [])
        for handler in handlers:
            try:
                handler(event_record["data"])
                event_record["status"] = "completed"
                logger.info(f"✅ 纸团已处理: {event_type} | {event.event_id}")
            except Exception as e:
                event_record["status"] = "failed"
                event_record["error"] = str(e)
                event_record["retries"] = event_record.get("retries", 0) + 1
                logger.error(f"❌ 纸团处理失败: {event_type} | {event.event_id} | {e}")
                if event_record["retries"] >= self._max_retries:
                    self._dead_letter.append(event_record)
                    logger.error(f"💀 纸团移入死信队列: {event_type} | {event.event_id}")

        if not handlers:
            logger.warning(f"⚠️ 无订阅者: {event_type} | {event.event_id}")
        # 关键点：这里是同步执行，发消息后立刻挨个调用处理函数，不是延迟排队。
    # ==================== 后台持久化 （存档功能）====================
     #开一个隐形后台小线程，程序运行期间一直循环：
    def _start_background_flush(self):
        """启动后台线程，定期将事件日志写入文件"""
        self._running = True

        def _flush_loop():
            while self._running:
                time.sleep(30)  # 每 30 秒持久化一次
                self._flush_to_file()
        #守护线程：主程序退出，这个后台线程也自动跟着停
        self._flush_thread = threading.Thread(target=_flush_loop, daemon=True)
        self._flush_thread.start()
    
    

    def _flush_to_file(self):
        """将事件日志和死信队列写入文件"""
        try:
            if self._event_log:
                with open("logs/event_log.json", "w", encoding="utf-8") as f:
                    # ✅ 现在所有对象都是可序列化的，直接使用默认的 json.dumps
                    json.dump(self._event_log[-1000:], f, ensure_ascii=False, indent=2)
                logger.debug(f"📝 事件日志已持久化 ({len(self._event_log)} 条)")

            if self._dead_letter:
                with open("logs/dead_letter.json", "w", encoding="utf-8") as f:
                    json.dump(self._dead_letter, f, ensure_ascii=False, indent=2)
                logger.debug(f"💀 死信队列已持久化 ({len(self._dead_letter)} 条)")
        except Exception as e:
            logger.error(f"❌ 持久化失败: {e}")

    # ==================== 健康检查 ====================
    #查看总线运行状态：总消息数、失败消息数、每种消息有多少人订阅。
    def get_health_status(self) -> dict:
        """返回星河健康状态"""
        return {
            "status": "ok",
            "total_events": len(self._event_log),
            "dead_letter_count": len(self._dead_letter),
            "handlers": {k: len(v) for k, v in self._handlers.items()}
        }
    #取出所有失败消息，人工排查BUG用。
    def get_dead_letters(self) -> list:
        """获取死信队列内容（供人工排查）"""
        return self._dead_letter
    #单纯标记「开始工作」，内存版不用额外启动服务。
    def start_consuming(self):
        """开始监听（内存版不需要实际启动，只更新状态）"""
        self._running = True
        logger.info("👂 星河开始监听...")
    # ==================== 生命周期 ====================
    #关闭总开关，让后台定时线程停止循环
    def shutdown(self):
        """优雅关闭：停止后台线程，最后一次持久化"""
        self._running = False
        self._flush_to_file()
        logger.info("👋 星河已关闭")


# 全局唯一星河实例
event_bus = EventBus()