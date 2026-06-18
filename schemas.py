from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime

class UserCreate(BaseModel):
    username: str = Field(example="zhangsan", description="用户名")
    password: str = Field(max_length=72, example="123456", min_length=6, description="密码")

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    is_active: bool
    created_at: datetime
    data: dict | None = None

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


#星海
class RoleWithPermissions(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: Optional[str]

class UserWithRoles(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    positions: List[RoleWithPermissions]

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# ==================== 会员 ====================
class MemberCreate(BaseModel):
    name: str = Field(..., min_length=1, example="张三")
    phone: str = Field(..., example="13800138000")
    initial_balance: float = Field(0.0, example=100.0)

class MemberUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = None

class MemberRead(BaseModel):
    id: int
    name: str
    phone: str
    balance: float
    status: str
    created_at: datetime
    model_config = {"from_attributes": True}

# ==================== 消费记录 ====================
class TransactionCreate(BaseModel):
    member_id: int
    type: str = Field(..., example="session")
    amount: float
    description: Optional[str] = None

class TransactionRead(BaseModel):
    id: int
    member_id: int
    type: str
    amount: float
    description: Optional[str]
    created_at: datetime
    model_config = {"from_attributes": True}

# ==================== 商品 ====================
class ProductCreate(BaseModel):
    name: str
    price: float
    stock: int = 0

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    is_active: Optional[bool] = None

class ProductRead(BaseModel):
    id: int
    name: str
    price: float
    stock: int
    is_active: bool
    created_at: datetime
    model_config = {"from_attributes": True}