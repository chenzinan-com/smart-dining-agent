"""
大模型和Embedding模型管理模块
- LLM: DeepSeek
- Embedding: 阿里云百炼 text-embedding-v3 (OpenAI兼容模式)
"""

import os
import logging
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

logger = logging.getLogger(__name__)


class LLMManager:
    """大模型管理器，单例模式"""

    _instance = None
    _llm = None
    _embeddings = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_llm(self):
        """获取DeepSeek LLM实例"""
        if self._llm is None:
            logger.info("🔧 初始化 DeepSeek LLM...")
            self._llm = ChatOpenAI(
                model=os.getenv("LLM_MODEL", "deepseek-chat"),
                api_key=os.getenv("DEEPSEEK_API_KEY"),
                base_url=os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com/v1"),
                temperature=0.3,
                max_tokens=2048,
            )
            logger.info(f"✅ DeepSeek LLM 初始化成功，模型: {os.getenv('LLM_MODEL', 'deepseek-chat')}")
        return self._llm

    def get_embeddings(self):
        """获取阿里云百炼 Embeddings 实例 (OpenAI兼容模式)"""
        if self._embeddings is None:
            logger.info("🔧 初始化阿里云百炼 Embedding...")
            self._embeddings = OpenAIEmbeddings(
                model=os.getenv("EMBEDDING_MODEL", "text-embedding-v3"),
                api_key=os.getenv("DASHSCOPE_API_KEY"),
                base_url=os.getenv("EMBEDDING_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
                dimensions=int(os.getenv("EMBEDDING_DIMENSION", "1024")),
                check_embedding_ctx_length=False,
            )
            logger.info(f"✅ Embedding 初始化成功，模型: {os.getenv('EMBEDDING_MODEL', 'text-embedding-v3')}, 维度: {os.getenv('EMBEDDING_DIMENSION', '1024')}")
        return self._embeddings


# 全局单例实例
llm_manager = LLMManager()


def get_llm():
    """获取LLM实例的快捷函数"""
    return llm_manager.get_llm()


def get_embeddings():
    """获取Embeddings实例的快捷函数"""
    return llm_manager.get_embeddings()


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    logging.basicConfig(level=logging.INFO)

    print("=" * 50)
    print("🧪 测试 LLM 和 Embedding 模型")
    print("=" * 50)

    print("\n📌 1. 检查环境变量:")
    api_key = os.getenv('DASHSCOPE_API_KEY', '')
    if api_key:
        print(f"   ✅ DASHSCOPE_API_KEY: {api_key[:10]}...{api_key[-4:]}")
    else:
        print("   ❌ DASHSCOPE_API_KEY: 未设置")
    print(f"   EMBEDDING_MODEL: {os.getenv('EMBEDDING_MODEL', 'text-embedding-v3')}")
    print(f"   EMBEDDING_DIMENSION: {os.getenv('EMBEDDING_DIMENSION', '1024')}")

    print("\n📌 2. 测试 DeepSeek LLM:")
    try:
        llm = get_llm()
        response = llm.invoke("你好，请用一句话介绍你自己")
        print(f"   ✅ LLM 响应: {response.content}")
    except Exception as e:
        print(f"   ❌ LLM 测试失败: {e}")

    print("\n📌 3. 测试阿里云百炼 Embedding (text-embedding-v3):")
    try:
        embeddings = get_embeddings()
        result = embeddings.embed_query("麻辣火锅")
        print(f"   ✅ Embedding 成功! 向量维度: {len(result)}")
        print(f"   前10个值: {result[:10]}")
    except Exception as e:
        print(f"   ❌ Embedding 测试失败: {e}")

    print("\n" + "=" * 50)
    print("✅ 测试完成!")