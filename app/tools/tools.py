"""
Agent 核心工具模块
包含三个工具：查询所有菜品、口味推荐菜品、创建预订
"""

import os
import sys
import logging
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from langchain.tools import tool
from sqlalchemy import text
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from clients.mysql_client import get_mysql_client
from clients.milvus_client import get_milvus_client
from clients.llm import get_embeddings

logger = logging.getLogger(__name__)


# ==================== Pydantic 入参模型 ====================

class MakeReservationInput(BaseModel):
    """预订工具入参"""
    num_people: int = Field(description="客人人数")
    num_children: int = Field(description="儿童人数", default=0)
    arrival_time: str = Field(description="到达时间，格式: YYYY-MM-DD HH")
    seat_preference: Optional[str] = Field(default=None, description="座位偏好，如：靠窗、包厢、安静角落等")
    main_dish_preference: Optional[str] = Field(default=None, description="主菜偏好，如：川菜、粤菜等")
    other_comments: Optional[str] = Field(default=None, description="其他备注需求")


# ==================== 工具1: 查询所有菜品 ====================

@tool
def search_all_main_dishes() -> str:
    """
    获取餐厅所有特色菜品列表。
    从 MySQL 数据库读取所有可用的菜品信息，包括名称、价格、分类、口味、辣度等。
    用户询问"有什么菜"、"推荐什么"、"菜单有哪些"时调用此工具。
    """
    logger.info("🔧 调用工具: search_all_main_dishes - 查询所有菜品")
    try:
        client = get_mysql_client()
        session = client.get_session()

        sql = text("""
            SELECT id, dish_name, price, category, description, 
                   spice_level, flavor, main_ingredients, is_vegetarian
            FROM menu_items 
            WHERE is_available = 1
            ORDER BY category, id
        """)

        result = session.execute(sql)
        dishes = result.fetchall()
        session.close()

        if not dishes:
            logger.warning("⚠️ 当前没有可用的菜品")
            return "❌ 当前没有可用的菜品"

        logger.info(f"✅ 查询到 {len(dishes)} 道菜品")

        # 格式化输出
        output = "📋 ===== 餐厅菜单 =====\n\n"
        current_category = None

        for dish in dishes:
            if dish.category != current_category:
                current_category = dish.category
                output += f"\n【{current_category}】\n"

            # 辣度显示
            spice_map = {0: "不辣", 1: "微辣", 2: "中辣", 3: "重辣"}
            spice = spice_map.get(dish.spice_level, "未知")

            # 素食标记
            veg = "🌱 " if dish.is_vegetarian else ""

            output += (
                f"  • {veg}{dish.dish_name} "
                f"¥{dish.price} | {dish.flavor or ''} | {spice}\n"
            )
            if dish.description:
                output += f"    {dish.description}\n"

        output += f"\n共 {len(dishes)} 道菜品"
        return output

    except Exception as e:
        logger.error(f"❌ 查询菜品失败: {e}")
        return f"❌ 查询菜品失败: {e}"


# ==================== 工具2: 口味推荐菜品 ====================

@tool
def main_dish_recommendation(user_preference: str) -> str:
    """
    根据用户口味偏好推荐菜品。
    用户输入"我喜欢辣的"、"推荐清淡的"、"想吃川菜"等口味描述时调用此工具。
    通过向量相似度检索匹配最符合用户口味的菜品。

    Args:
        user_preference: 用户的口味偏好描述，如"我喜欢麻辣"、"清淡健康"、"想吃甜的"等
    """
    logger.info(f"🔧 调用工具: main_dish_recommendation - 用户偏好: {user_preference}")
    try:
        # 1. 将用户偏好转换为向量
        logger.info("🧮 正在生成用户偏好向量...")
        embeddings = get_embeddings()
        query_vector = embeddings.embed_query(user_preference)
        logger.info(f"✅ 用户偏好向量生成完成，维度: {len(query_vector)}")

        # 2. 在 Milvus 中检索相似菜品
        logger.info("🔍 正在 Milvus 中检索相似菜品...")
        milvus = get_milvus_client()
        collection = milvus.get_collection()
        collection.load()

        search_params = {
            "metric_type": "COSINE",
            "params": {"nprobe": 10}
        }

        results = collection.search(
            data=[query_vector],
            anns_field="embedding",
            param=search_params,
            limit=5,
            output_fields=["dish_id", "dish_name", "category", "flavor"]
        )

        if not results or len(results[0]) == 0:
            logger.warning(f"⚠️ 未找到符合 '{user_preference}' 口味的菜品")
            return f"❌ 未找到符合 '{user_preference}' 口味的菜品"

        logger.info(f"✅ Milvus 检索到 {len(results[0])} 个相似菜品")

        # 3. 根据检索到的 dish_id 从 MySQL 获取完整信息
        dish_ids = [hit.entity.get("dish_id") for hit in results[0]]
        logger.info(f"📋 从 MySQL 获取菜品详情: dish_ids={dish_ids}")

        client = get_mysql_client()
        session = client.get_session()

        placeholders = ",".join([str(i) for i in dish_ids])
        sql = text(f"""
            SELECT id, dish_name, price, category, description, 
                   spice_level, flavor, main_ingredients, is_vegetarian
            FROM menu_items 
            WHERE id IN ({placeholders}) AND is_available = 1
        """)

        result = session.execute(sql)
        dishes = result.fetchall()
        session.close()

        if not dishes:
            logger.warning(f"⚠️ MySQL 中未找到对应的菜品详情")
            return f"❌ 未找到符合 '{user_preference}' 口味的菜品"

        logger.info(f"✅ 获取到 {len(dishes)} 个菜品详情")

        # 4. 格式化输出
        output = f"🍽️ 根据 '{user_preference}' 为您推荐:\n\n"
        spice_map = {0: "不辣", 1: "微辣", 2: "中辣", 3: "重辣"}

        for dish in dishes:
            veg = "🌱 " if dish.is_vegetarian else ""
            spice = spice_map.get(dish.spice_level, "未知")
            output += (
                f"  • {veg}{dish.dish_name} "
                f"¥{dish.price} | {dish.flavor or ''} | {spice}\n"
            )
            if dish.description:
                output += f"    {dish.description}\n"

        return output

    except Exception as e:
        logger.error(f"❌ 推荐菜品失败: {e}")
        return f"❌ 推荐菜品失败: {e}"


# ==================== 工具3: 创建预订 ====================

@tool(args_schema=MakeReservationInput)
def make_reservation(
        num_people: int,
        num_children: int,
        arrival_time: str,
        seat_preference: Optional[str] = None,
        main_dish_preference: Optional[str] = None,
        other_comments: Optional[str] = None
) -> str:
    """
    创建餐厅预订订单。
    用户提供人数、到达时间等信息时调用此工具。
    预订成功后返回预订ID和确认信息。
    """
    logger.info(f"🔧 调用工具: make_reservation - 人数:{num_people}, 儿童:{num_children}, 时间:{arrival_time}")
    try:
        # 1. 处理时间格式
        arrival_time_clean = arrival_time.strip()

        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d %H",
        ]

        arrival_dt = None
        for fmt in formats:
            try:
                arrival_dt = datetime.strptime(arrival_time_clean, fmt)
                if fmt == "%Y-%m-%d %H":
                    arrival_time_clean = arrival_time_clean + ":00:00"
                elif fmt == "%Y-%m-%d %H:%M":
                    arrival_time_clean = arrival_time_clean + ":00"
                logger.info(f"✅ 时间格式解析成功: {arrival_time_clean}")
                break
            except ValueError:
                continue

        if arrival_dt is None:
            logger.warning(f"⚠️ 时间格式错误: {arrival_time}")
            return "❌ 时间格式错误，请使用格式: YYYY-MM-DD HH 或 YYYY-MM-DD HH:MM 或 YYYY-MM-DD HH:MM:SS"

        # 2. 验证人数
        if num_people <= 0:
            logger.warning(f"⚠️ 人数无效: {num_people}")
            return "❌ 人数必须大于0"
        if num_children < 0:
            logger.warning(f"⚠️ 儿童人数无效: {num_children}")
            return "❌ 儿童人数不能为负数"

        # 3. 插入预订记录
        logger.info("📝 正在插入预订记录到数据库...")
        client = get_mysql_client()
        session = client.get_session()

        sql = text("""
            INSERT INTO reservation_order (
                num_people, num_children, arrival_time, 
                seat_preference, main_dish_preference, other_comments
            ) VALUES (
                :num_people, :num_children, :arrival_time,
                :seat_preference, :main_dish_preference, :other_comments
            )
        """)

        session.execute(sql, {
            "num_people": num_people,
            "num_children": num_children,
            "arrival_time": arrival_time_clean,
            "seat_preference": seat_preference,
            "main_dish_preference": main_dish_preference,
            "other_comments": other_comments
        })
        session.commit()

        # 4. 获取插入的ID
        result = session.execute(text("SELECT LAST_INSERT_ID()"))
        reservation_id = result.fetchone()[0]
        session.close()

        logger.info(f"✅ 预订创建成功 - 预订号: {reservation_id}")

        # 5. 格式化输出
        output = f"""✅ 预订成功!

📋 预订信息:
  • 预订号: {reservation_id}
  • 人数: {num_people} 人 (儿童: {num_children} 人)
  • 到达时间: {arrival_time_clean}
  • 座位偏好: {seat_preference or '无'}
  • 主菜偏好: {main_dish_preference or '无'}
  • 备注: {other_comments or '无'}

请按时到店用餐，祝您用餐愉快！🍽️"""

        return output

    except Exception as e:
        logger.error(f"❌ 创建预订失败: {e}")
        return f"❌ 创建预订失败: {e}"


# ==================== 工具列表 ====================

AGENT_TOOLS = [
    search_all_main_dishes,
    main_dish_recommendation,
    make_reservation,
]

# ==================== 测试代码 ====================

if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()

    logging.basicConfig(level=logging.INFO)

    print("=" * 50)
    print("🧪 测试 Agent 工具")
    print("=" * 50)

    print("\n📌 3. 测试 make_reservation:")
    result = make_reservation.invoke({
        "num_people": 4,
        "num_children": 1,
        "arrival_time": "2026-07-02 19:03:00",
        "seat_preference": "靠窗",
        "main_dish_preference": "川菜",
        "other_comments": "需要宝宝椅"
    })
    print(result)

    print("\n" + "=" * 50)
    print("✅ 测试完成!")