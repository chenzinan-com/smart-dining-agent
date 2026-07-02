"""
数据同步脚本：将 MySQL 中的菜品数据同步到 Milvus 向量数据库
"""

import os
import sys
import time
import logging
from typing import List, Dict, Any

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from clients.mysql_client import get_mysql_client
from clients.milvus_client import get_milvus_client
from clients.llm import get_embeddings
from sqlalchemy import text

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataSyncer:

    def __init__(self):
        self.mysql_client = get_mysql_client()
        self.milvus_client = get_milvus_client()
        self.embeddings = get_embeddings()
        self.batch_size = 10  # text-embedding-v3 每批最多10条

    def get_dishes_from_mysql(self) -> List[Dict[str, Any]]:
        logger.info("📥 从 MySQL 读取菜品数据...")

        session = self.mysql_client.get_session()
        sql = text("""
            SELECT id, dish_name, description, category, 
                   spice_level, flavor, main_ingredients, cooking_method
            FROM menu_items 
            WHERE is_available = 1
        """)
        result = session.execute(sql)
        dishes = result.fetchall()
        session.close()

        logger.info(f"✅ 读取到 {len(dishes)} 道菜品")
        return dishes

    def generate_dish_text(self, dish) -> str:
        parts = [
            dish.dish_name or "",
            dish.category or "",
            dish.flavor or "",
            dish.main_ingredients or "",
            dish.cooking_method or "",
            dish.description or "",
        ]
        spice_map = {0: "不辣", 1: "微辣", 2: "中辣", 3: "重辣"}
        spice = spice_map.get(dish.spice_level, "")
        if spice:
            parts.append(spice)
        return " ".join([p for p in parts if p])

    def create_milvus_collection(self):
        logger.info("📦 创建 Milvus 集合...")

        from pymilvus import Collection, CollectionSchema, FieldSchema, DataType, utility

        collection_name = os.getenv("MILVUS_COLLECTION_NAME", "dish_embeddings")
        dimension = int(os.getenv("EMBEDDING_DIMENSION", "1024"))

        if utility.has_collection(collection_name):
            logger.info(f"⚠️ 集合 {collection_name} 已存在，删除重建...")
            Collection(collection_name).drop()

        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="dish_id", dtype=DataType.INT64),
            FieldSchema(name="dish_name", dtype=DataType.VARCHAR, max_length=255),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=100),
            FieldSchema(name="flavor", dtype=DataType.VARCHAR, max_length=200),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dimension),
        ]

        schema = CollectionSchema(fields, description="菜品向量集合")
        collection = Collection(collection_name, schema)

        index_params = {
            "metric_type": "COSINE",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 128}
        }
        collection.create_index("embedding", index_params)

        logger.info(f"✅ 集合 {collection_name} 创建成功")
        return collection

    def sync(self):
        logger.info("=" * 50)
        logger.info("🚀 开始同步数据: MySQL → Milvus")
        logger.info("=" * 50)

        start_time = time.time()

        self.milvus_client.connect()
        collection = self.create_milvus_collection()

        dishes = self.get_dishes_from_mysql()
        if not dishes:
            logger.warning("⚠️ 没有需要同步的数据")
            return

        # 准备所有数据
        texts = [self.generate_dish_text(dish) for dish in dishes]
        all_embeddings = []

        # 分批生成向量（每批最多10条）
        logger.info(f"🧮 分批生成菜品向量 (每批 {self.batch_size} 条)...")
        for i in range(0, len(texts), self.batch_size):
            batch_texts = texts[i:i+self.batch_size]
            logger.info(f"   处理第 {i//self.batch_size + 1} 批 ({len(batch_texts)} 条)...")
            batch_embeddings = self.embeddings.embed_documents(batch_texts)
            all_embeddings.extend(batch_embeddings)

        logger.info(f"✅ 向量生成完成，共 {len(all_embeddings)} 条")

        # 准备插入数据
        dish_ids = [dish.id for dish in dishes]
        dish_names = [dish.dish_name for dish in dishes]
        categories = [dish.category for dish in dishes]
        flavors = [dish.flavor or "" for dish in dishes]

        # 分批插入 Milvus
        logger.info("📤 分批插入向量数据到 Milvus...")
        for i in range(0, len(dishes), self.batch_size):
            batch_dish_ids = dish_ids[i:i+self.batch_size]
            batch_dish_names = dish_names[i:i+self.batch_size]
            batch_categories = categories[i:i+self.batch_size]
            batch_flavors = flavors[i:i+self.batch_size]
            batch_embeddings = all_embeddings[i:i+self.batch_size]

            entities = [
                batch_dish_ids,
                batch_dish_names,
                batch_categories,
                batch_flavors,
                batch_embeddings
            ]
            collection.insert(entities)
            logger.info(f"   插入第 {i//self.batch_size + 1} 批...")

        collection.flush()
        collection.load()

        elapsed_time = time.time() - start_time
        logger.info(f"✅ 同步完成! 共插入 {len(dishes)} 条数据，耗时 {elapsed_time:.2f} 秒")
        logger.info(f"📊 集合 '{collection.name}' 共有 {collection.num_entities} 条向量")


def main():
    from dotenv import load_dotenv
    load_dotenv()

    syncer = DataSyncer()
    syncer.sync()


if __name__ == "__main__":
    main()