import uuid
from starlette.middleware.base import BaseHTTPMiddleware
import logging
from app.core.context import request_id_var

logger = logging.getLogger(__name__)


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        token = request_id_var.set(request_id)

        logger.info(f"➡️  {request.method} {request.url.path}")

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id

        logger.info(f"⬅️  {request.method} {request.url.path} -> {response.status_code}")

        request_id_var.reset(token)
        return response