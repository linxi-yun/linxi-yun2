# linxi-yun2 — 门店会员管理系统

## 📖 项目简介
基于 **FastAPI + SQLModel** 的门店会员管理系统，支持会员开卡、充值、消费记录管理、商品管理等功能。内置 JWT 认证、星河事件驱动、定时任务、健康检查、请求追踪等企业级基础能力。

## 作者
林晞（卢云龙）| linxi-yun2

**本项目是 `linxi-yun1`（RBAC 基础模块）的业务扩展版本**，保留了用户认证、分层架构、事件驱动等核心骨架，新增了会员、消费、商品三大业务模块，适用于网吧、棋牌室、健身房、台球厅等小型实体门店。

## 🛠️ 技术栈
- **后端框架**：FastAPI
- **ORM**：SQLModel (SQLAlchemy)
- **认证**：JWT + bcrypt 密码哈希
- **数据库**：SQLite（开发）/ PostgreSQL（生产）
- **事件驱动**：内置 EventBus（星河）—— 用于模块间解耦
- **定时任务**：APScheduler（每日自动分析用户行为）
- **容器化**：Docker + Docker Compose

## 🚀 快速开始

### 1. 克隆项目
```bash
git clone <你的仓库地址>
cd linxi-yun2
```

2. 配置环境变量

复制 .env.example 为 .env，根据需要修改配置：

```bash
cp .env.example .env
```

主要配置项：

```ini
DATABASE_URL=sqlite+aiosqlite:///./rbac.db
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

3. 一键启动

```bash
docker compose up -d --build
```

4. 访问 API 文档

浏览器打开 http://localhost:8000/docs，你将看到 Swagger UI。

默认管理员账号：admin / admin123

📚 核心接口

模块 接口前缀 说明
认证 /yun/v1/ 注册、登录、Token 获取
用户管理 /yun/v1/users 用户增删改查、当前用户信息
会员管理 /yun/v1/members 会员开卡、查询、修改、删除
消费记录 /yun/v1/transactions 消费记录查询（开发中）
商品管理 /yun/v1/products 商品增删改查（开发中）

所有接口均需在 Swagger 右上角 Authorize 按钮中输入 admin 的 Token 后方可调用。

🧱 项目结构

```text
linxi-yun2/
├── main.py                 # 应用主入口
├── config.py               # 配置管理（环境变量）
├── database.py             # 数据库引擎
├── dependencies.py         # 依赖注入
├── security.py             # JWT 认证工具
├── models.py               # 数据库模型（User、Member、Transaction、Product）
├── schemas.py              # Pydantic 校验模型
├── core/                   # 基础设施（日志、中间件、健康检查）
├── routers/                # 路由层
│   ├── auth_router.py
│   ├── user_router.py
│   ├── member_router.py
│   ├── transaction_router.py
│   └── product_router.py
├── service/                # 服务层
│   ├── user_service.py
│   ├── member_service.py
│   ├── transaction_service.py
│   └── product_service.py
├── repository/             # 仓储层
│   ├── base_repository.py
│   ├── user_repository.py
│   ├── member_repository.py
│   ├── transaction_repository.py
│   └── product_repository.py
├── events/                 # 星河事件系统（内部解耦）
├── scheduler.py            # 定时任务调度（用户画像分析）
├── docker-compose.yml      # Docker 一键部署配置
├── Dockerfile              # 应用镜像构建文件
└── README.md               # 本文件
```

⚙️ 开发指南

新建业务模块（以会员为例）

1. 模型层 (models.py)：定义 Member 表
2. 校验层 (schemas.py)：定义 MemberCreate、MemberUpdate、MemberRead
3. 仓储层 (repository/member_repository.py)：封装数据库操作
4. 服务层 (service/member_service.py)：处理业务逻辑
5. 路由层 (routers/member_router.py)：暴露 API 接口
6. 注册路由 (main.py)：app.include_router(member_router.router)

所有业务模块均遵循 Router → Service → Repository → Model 分层架构。

添加星河事件

1. 在 events/event_types.py 中定义事件类型
2. 在 events/subscribers.py 中注册订阅者
3. 在业务代码中调用 await event_bus.publish(YourEvent(...))

星河负责处理会员注册后的欢迎短信、行为日志记录等非核心业务，避免接口阻塞。

定时任务

linxi-yun2 内置了一个定时画像分析器，每天凌晨 2 点自动分析用户行为日志并更新用户喜好标签。你可以在 scheduler.py 中修改或新增定时任务。

📦 部署指南

Docker 部署（推荐）

1. 安装 Docker Desktop
2. 进入项目根目录
3. 执行 docker compose up -d --build
4. 访问 http://your-server-ip:8000/docs

裸机部署

1. 安装 Python 3.11+、SQLite（或 PostgreSQL）
2. 执行 pip install -r requirements.txt
3. 配置 .env 文件
4. 执行 uvicorn main:app --host 0.0.0.0 --port 8000

🏥 健康检查

启动后访问 http://localhost:8000/health，返回系统健康状态（数据库连接、星河状态等）。

🔧 常用命令

```bash
# 启动服务
docker compose up -d --build

# 查看日志
docker compose logs -f api

# 停止服务
docker compose down

# 运行测试（如果有）
pytest tests/ -v
```

📄 许可证

MIT