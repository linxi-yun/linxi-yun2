# core/logger.py— 日志配置中心
import logging
import os
from logging.handlers import RotatingFileHandler

# 确保日志目录存在创建logs日志文件夹
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

def setup_logger(name: str) -> logging.Logger:
    """创建带有统一格式的日志器"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)  # 全局最低级别

    # 防止重复添加处理器
    if logger.handlers:
        return logger

    # 日志格式：时间 | 级别 | 请求ID | 模块名 | 消息
    # 找到类似这行，确保使用了 defaults 参数
    formatter = logging.Formatter(
        "[%(asctime)s] | %(levelname)-8s | %(request_id)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        defaults={"request_id": "-"}  # ✅ 这行是关键，给 request_id 一个默认值
    )

    # 控制台输出（开发环境）
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件输出（生产环境，自动分割，保留最近7天）
    file_handler = RotatingFileHandler(
        os.path.join(LOG_DIR, "app.log"),
        maxBytes=10 * 1024 * 1024,  # 10MB 切割一次
        backupCount=7,               # 保留最近7个备份
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger

# 全局根日志器
root_logger = setup_logger("rbac-system")