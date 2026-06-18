📁 新的星河目录结构

```text
events/
├── __init__.py          # 默认导出
├── event_bus.py         # RabbitMQ 事件总线（核心引擎）
├── event_types.py       # 所有纸团定义
├── subscribers.py       # 所有订阅者统一注册
├── health.py            # 星河健康检查
└── dlx_handler.py       # 死信处理器（处理失败的消息）
```