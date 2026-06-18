# core/sentry_config.py— Sentry 集成
import os

SENTRY_DSN = os.getenv("SENTRY_DSN", "")

def capture_exception(exc: Exception, request_id: str = ""):
    """发送异常到 Sentry（如果已配置）"""
    if SENTRY_DSN:
        try:
            import sentry_sdk
            with sentry_sdk.configure_scope() as scope:
                scope.set_tag("request_id", request_id)
            sentry_sdk.capture_exception(exc)
        except ImportError:
            pass