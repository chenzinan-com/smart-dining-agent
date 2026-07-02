import logging
from context import request_id_var


class RequestIDFilter(logging.Filter):
    """日志过滤器，自动给每条日志加上 request_id"""
    def filter(self, record):
        record.request_id = request_id_var.get()
        return True


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - [%(request_id)s] - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("app.log", encoding="utf-8")
        ]
    )
    # 给所有 handler 添加过滤器
    for handler in logging.root.handlers:
        handler.addFilter(RequestIDFilter())