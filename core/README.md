core/
├── __init__.py          # 空文件，标识为包
├── logger.py            # 日志配置中心
├── middleware.py         # 中间件：请求追踪 + 全局异常兜底
└── sentry_config.py     # Sentry 集成（可选）

组件 文件 功能
结构化日志 core/logger.py 统一格式、自动写入文件、自动切割归档
请求追踪 core/middleware.py 每个请求有唯一ID、记录耗时、响应状态码
异常兜底 core/middleware.py 捕获所有未处理异常，记录完整堆栈
Sentry 集成 core/sentry_config.py 可选，配置后自动推送告警