"""
Milvus向量数据库客户端
只负责连接管理
"""

import os
import logging
from pymilvus import connections, Collection, utility

logger = logging.getLogger(__name__)


class MilvusClient:
    """Milvus客户端单例"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connected = False
            cls._instance._collection = None
        return cls._instance

    def connect(self):
        """连接Milvus"""
        if not self._connected:
            try:
                logger.info("🔌 正在连接Milvus...")
                host = os.getenv("MILVUS_HOST", "localhost")
                port = os.getenv("MILVUS_PORT", "19530")

                connections.connect(
                    alias="default",
                    host=host,
                    port=port,
                )
                self._connected = True
                logger.info(f"✅ Milvus连接成功: {host}:{port}")
            except Exception as e:
                logger.error(f"❌ Milvus连接失败: {e}")
                raise e
        return self

    def get_collection(self) -> Collection:
        """获取菜品向量集合"""
        if self._collection is None:
            logger.info("🔍 正在获取Milvus集合...")
            self.connect()
            collection_name = os.getenv("MILVUS_COLLECTION_NAME", "dish_embeddings")

            if utility.has_collection(collection_name):
                self._collection = Collection(collection_name)
                logger.info(f"✅ 加载集合成功: {collection_name}, 向量数: {self._collection.num_entities}")
            else:
                logger.error(f"❌ 集合 {collection_name} 不存在")
                raise ValueError(f"❌ 集合 {collection_name} 不存在，请先运行 sync_data_to_milvus.py 同步数据")

        return self._collection

    def close(self):
        """关闭连接"""
        if self._connected:
            connections.disconnect("default")
            self._connected = False
            self._collection = None
            logger.info("✅ Milvus连接已关闭")


# 全局单例实例
milvus_client = MilvusClient()


def get_milvus_client() -> MilvusClient:
    """获取Milvus客户端实例的快捷函数"""
    return milvus_client


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    logging.basicConfig(level=logging.INFO)

    print("=" * 50)
    print("🧪 测试 Milvus 客户端连接")
    print("=" * 50)

    try:
        client = get_milvus_client()
        client.connect()
        print("   ✅ Milvus连接成功!")

        # 测试获取集合
        collection = client.get_collection()
        print(f"   ✅ 集合加载成功: {collection.name}")
        print(f"   📊 向量数量: {collection.num_entities}")

    except Exception as e:
        print(f"   ❌ Milvus连接失败: {e}")

    print("\n" + "=" * 50)
    print("✅ 测试完成!")