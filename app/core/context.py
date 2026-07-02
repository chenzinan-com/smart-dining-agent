import contextvars

# 全局上下文变量，存储当前请求的 request_id
request_id_var: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="N/A")