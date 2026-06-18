# 🧱 文件三：events/subscribers.py — 订阅者注册

import logging
from events.event_bus import event_bus
from events.event_types import UserRegisteredEvent, PostViewedEvent

logger = logging.getLogger("event_bus.subscribers")

def handle_user_registered(event):
    logger.info(f"📧 发送欢迎邮件给 {event.get('username')}")

def handle_post_viewed(event):
    logger.info(f"📋 用户 {event.get('user_id')} 浏览了 {event.get('post_title')}")

def start_all_listeners():
    event_bus.subscribe("UserRegisteredEvent", handle_user_registered)
    event_bus.subscribe("PostViewedEvent", handle_post_viewed)
    event_bus.start_consuming()
    logger.info("🌟 所有星河监听已启动")
