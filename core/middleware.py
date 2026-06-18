# core/middleware.py— 中间件
import time
import uuid
import traceback
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from core.logger import root_logger
from core.sentry_config import capture_exception  # 可选

class RequestTraceMiddleware(BaseHTTPMiddleware):
    """为每个请求注入唯一追踪ID，并记录耗时和异常"""

    async def dispatch(self, request: Request, call_next):
        # 1. 生成唯一请求ID
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id

        # 2. 记录请求到达
        start_time = time.perf_counter()
        logger = root_logger.getChild("middleware")
        logger.info(
            f"--> {request.method} {request.url.path}",
            extra={"request_id": request_id}
        )

        try:
            # 3. 处理请求
            response = await call_next(request)
            process_time = time.perf_counter() - start_time

            # 4. 记录成功响应
            logger.info(
                f"<-- {request.method} {request.url.path} {response.status_code} {process_time:.4f}s",
                extra={"request_id": request_id}
            )
            response.headers["X-Request-ID"] = request_id
            return response

        except Exception as exc:
            process_time = time.perf_counter() - start_time

            # 5. 记录未捕获异常
            logger.error(
                f"!!! {request.method} {request.url.path} {process_time:.4f}s | "
                f"{type(exc).__name__}: {str(exc)}",
                extra={"request_id": request_id}
            )
            logger.error(
                f"Traceback:\n{traceback.format_exc()}",
                extra={"request_id": request_id}
            )

            # 6. 发送到 Sentry（如果配置了）
            capture_exception(exc, request_id=request_id)

            # 7. 重新抛出，让 FastAPI 的默认异常处理器接管
            raise exc