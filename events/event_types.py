# 🧱 文件二：events/event_types.py — 纸团定义

from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import uuid

class EventBase(BaseModel):
    """所有纸团的基类"""
    event_id: str = ""
    timestamp: datetime = None

    def __init__(self, **data):
        super().__init__(**data)
        self.event_id = str(uuid.uuid4())
        self.timestamp = datetime.utcnow()

class UserRegisteredEvent(EventBase):
    user_id: int
    username: str

class PostViewedEvent(EventBase):
    user_id: int
    post_id: int
    post_title: str

# 未来新增纸团类型在此添加
#会员事件
class MemberCreatedEvent(EventBase):
    member_id: int
    name: str
    phone: str