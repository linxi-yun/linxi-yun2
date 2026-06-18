from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

# ==================== 用户表 (继承自 linxi-yun1) ====================
class User(SQLModel, table=True):
    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    hashed_password: str
    role: str = Field(default="staff")  # "admin" 老板, "staff" 员工
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

# ==================== 会员表 ====================
class Member(SQLModel, table=True):
    __tablename__ = "members"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    phone: str = Field(unique=True, index=True)
    balance: float = Field(default=0.0)  # 余额
    status: str = Field(default="active")  # active, suspended, closed
    created_at: datetime = Field(default_factory=datetime.utcnow)

# ==================== 消费记录表 ====================
class Transaction(SQLModel, table=True):
    __tablename__ = "transactions"
    id: Optional[int] = Field(default=None, primary_key=True)
    member_id: int = Field(foreign_key="members.id")
    type: str  # "recharge" 充值, "session" 计时消费, "product" 商品消费
    amount: float  # 金额 (正数充值, 负数消费)
    description: Optional[str] = None  # 描述, e.g. "2小时上网", "购买矿泉水"
    created_at: datetime = Field(default_factory=datetime.utcnow)

# ==================== 商品表 ====================
class Product(SQLModel, table=True):
    __tablename__ = "products"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    price: float
    stock: int = Field(default=0)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

# ==================== 用户行为日志表 ====================
class UserBehaviorLog(SQLModel, table=True):
    __tablename__ = "user_behavior_logs"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int
    event_type: str  # 例如 "MemberCreated", "PostViewed"
    event_data: str  # 把整个事件对象转成 JSON 字符串存下来
    created_at: datetime = Field(default_factory=datetime.utcnow)