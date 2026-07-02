"""
FastAPI 主入口
"""

import sys
import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles  # ← 新增

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app.logging_config import setup_logging
from app.api.middleware.request_id import RequestIDMiddleware
from app.core.config import settings
from app.core.lifespan import lifespan
from app.api.routes import chat

logger = logging.getLogger(__name__)
setup_logging()

# 创建应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# CORS

app.add_middleware(RequestIDMiddleware)
app.include_router(chat.router, prefix="")
# ===== 托管前端（新增） =====
frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
    logger.info(f"✅ 前端托管成功: {frontend_path}")
else:
    logger.warning(f"⚠️ 前端目录不存在: {frontend_path}")

# 注册路由


# 健康检查
@app.get("/health")
async def health():
    return {"status": "ok", "service": settings.APP_NAME}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        reload_dirs=["."],  # 监控整个项目目录
    )