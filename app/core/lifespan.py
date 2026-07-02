"""
生命周期管理
应用启动时初始化资源，关闭时释放资源
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

#from app.core.config import settings
from clients.mysql_client import get_mysql_client
from clients.milvus_client import get_milvus_client
from agent import get_agent

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    """
    logger.info("=" * 50)
    logger.info("🚀 应用启动中...")
    logger.info("=" * 50)

    # 1. 连接 MySQL
    logger.info("📦 连接 MySQL...")
    mysql_client = get_mysql_client()
    mysql_client.connect()

    # 2. 连接 Milvus
    logger.info("📦 连接 Milvus...")
    milvus_client = get_milvus_client()
    milvus_client.connect()

    # 3. 加载 Agent
    logger.info("📦 加载 Agent...")
    agent = get_agent()
    app.state.agent = agent
    logger.info("✅ Agent 加载完成")

    logger.info("=" * 50)
    logger.info("✅ 应用启动完成，服务已就绪")
    logger.info("=" * 50)

    yield

    # 关闭时清理
    logger.info("=" * 50)
    logger.info("🛑 应用关闭中...")
    mysql_client.close()
    milvus_client.close()
    logger.info("✅ 应用已关闭")
    logger.info("=" * 50)