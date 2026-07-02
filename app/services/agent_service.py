"""
Agent 服务层
封装 Agent 调用逻辑，供路由层使用
"""

import sys
import os
import logging
from typing import Optional, AsyncGenerator

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent import get_agent

logger = logging.getLogger(__name__)


class AgentService:
    """Agent 服务"""

    def __init__(self):
        self.agent = None

    def init(self):
        """初始化 Agent"""
        if self.agent is None:
            logger.info("🚀 初始化 AgentService...")
            self.agent = get_agent()
            logger.info("✅ AgentService 初始化完成")

    def chat(self, message: str, session_id: str = "default") -> str:
        """
        同步对话
        """
        if self.agent is None:
            self.init()

        logger.info(f"👤 [{session_id}]: {message}")

        config = {"configurable": {"thread_id": session_id}}
        result = self.agent.invoke(
            {"messages": [{"role": "user", "content": message}]},
            config=config
        )

        reply = result["messages"][-1].content
        logger.info(f"🤖 [{session_id}]: {reply}")
        return reply

    async def chat_stream(self, message: str, session_id: str = "default"):
        """异步流式对话 - 临时模拟流式"""
        if self.agent is None:
            self.init()

        logger.info(f"👤 [{session_id}]: {message}")

        config = {"configurable": {"thread_id": session_id}}

        try:
            yield {"type": "status", "content": "正在思考..."}

            # 同步调用，获取完整回复
            result = self.agent.invoke(
                {"messages": [{"role": "user", "content": message}]},
                config=config
            )

            reply = result["messages"][-1].content
            logger.info(f"🤖 [{session_id}]: {reply}")

            # 逐字模拟流式输出
            for char in reply:
                yield {"type": "chunk", "content": char}

            yield {"type": "status", "content": "完成"}

        except Exception as e:
            logger.error(f"❌ 流式对话失败: {e}")
            yield {"type": "error", "content": str(e)}


# 全局单例
_agent_service = None


def get_agent_service() -> AgentService:
    global _agent_service
    if _agent_service is None:
        _agent_service = AgentService()
        _agent_service.init()
    return _agent_service
# ==================== 测试代码 ====================

if __name__ == "__main__":
    from dotenv import load_dotenv
    import asyncio

    load_dotenv()

    logging.basicConfig(level=logging.INFO)

    print("=" * 50)
    print("🧪 测试 AgentService")
    print("=" * 50)

    service = get_agent_service()

    # 测试1: 同步对话
    print("\n📌 测试1: 同步对话")
    reply = service.chat("有什么菜推荐？", session_id="test_001")
    print(f"回复: {reply}")

    print("\n" + "=" * 50)
    print("✅ 测试完成!")