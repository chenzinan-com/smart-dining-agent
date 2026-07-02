"""
高德地图MCP工具
提供路径规划、地点搜索、距离估算等功能
"""

import os
import logging
import requests
from typing import Optional, Dict, Any, List
from langchain.tools import tool
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


# ==================== Pydantic 入参模型 ====================

class RoutePlanningInput(BaseModel):
    """路径规划入参"""
    origin: str = Field(description="起点经纬度，格式: '经度,纬度'，例如 '116.481028,39.989643'")
    destination: str = Field(description="终点经纬度，格式: '经度,纬度'，例如 '116.465302,40.004717'")
    waypoints: Optional[str] = Field(default=None, description="途经点，多个用'|'分隔，格式同上")
    strategy: Optional[str] = Field(default="0",
                                    description="驾车策略: 0-速度优先, 1-费用优先, 2-距离优先, 3-不走高速, 4-躲避拥堵, 5-多策略")


class GeocodeInput(BaseModel):
    """地理编码入参"""
    address: str = Field(description="详细地址，例如 '北京市朝阳区望京SOHO'")


class ReGeocodeInput(BaseModel):
    """逆地理编码入参"""
    location: str = Field(description="经纬度坐标，格式: '经度,纬度'，例如 '116.481028,39.989643'")


class POISearchInput(BaseModel):
    """POI搜索入参"""
    keywords: str = Field(description="搜索关键词，例如 '川菜'")
    location: Optional[str] = Field(default=None, description="中心点经纬度，格式: '经度,纬度'")
    radius: Optional[int] = Field(default=1000, description="搜索半径(米)，默认1000")
    types: Optional[str] = Field(default=None, description="POI类型，例如 '050000'(餐饮)")


class DistanceInput(BaseModel):
    """距离测量入参"""
    origins: str = Field(description="起点经纬度，格式: '经度,纬度'")
    destinations: str = Field(description="终点经纬度，格式: '经度,纬度'")


# ==================== 高德API工具类 ====================

class GaodeAPI:
    """高德地图API封装"""

    BASE_URL = "https://restapi.amap.com/v3"
    _api_key = None

    @classmethod
    def get_api_key(cls):
        if cls._api_key is None:
            cls._api_key = os.getenv("GAODE_API_KEY")
            if not cls._api_key:
                logger.error("❌ GAODE_API_KEY 未设置")
                raise ValueError("❌ GAODE_API_KEY 未设置，请在.env中配置")
            logger.info("✅ 高德API Key 加载成功")
        return cls._api_key

    @classmethod
    def _request(cls, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """发送HTTP请求"""
        params["key"] = cls.get_api_key()
        url = f"{cls.BASE_URL}/{endpoint}"

        logger.debug(f"📤 高德API请求: {endpoint}, params={params}")

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get("status") == "1":
                logger.debug(f"✅ 高德API响应成功: {endpoint}")
                return data
            else:
                info = data.get("info", "未知错误")
                infocode = data.get("infocode", "")
                logger.error(f"❌ 高德API错误: {info} (code: {infocode})")
                raise Exception(f"高德API错误: {info} (code: {infocode})")

        except requests.exceptions.RequestException as e:
            logger.error(f"❌ 高德API请求失败: {e}")
            raise e


# ==================== 工具函数 ====================

@tool(args_schema=RoutePlanningInput)
def gaode_route_planning(origin: str, destination: str, waypoints: Optional[str] = None, strategy: str = "0") -> str:
    """
    驾车路径规划工具。
    根据起点和终点经纬度，规划驾车路线，返回距离、时间和路线信息。
    适用于用户需要从当前位置前往餐厅的场景。
    """
    logger.info(f"🔧 调用工具: gaode_route_planning - 起点:{origin}, 终点:{destination}")
    params = {
        "origin": origin,
        "destination": destination,
        "strategy": strategy,
        "extensions": "all",
    }
    if waypoints:
        params["waypoints"] = waypoints

    try:
        data = GaodeAPI._request("direction/driving", params)
        route = data.get("route", {})
        paths = route.get("paths", [])

        if not paths:
            logger.warning("⚠️ 未找到有效路线")
            return "❌ 未找到有效路线"

        path = paths[0]
        distance = int(path.get("distance", 0))
        duration = int(path.get("duration", 0))
        traffic_lights = path.get("traffic_lights", 0)

        logger.info(f"✅ 路线规划成功 - 距离:{distance}米, 时间:{duration}秒")

        result = f"""🚗 驾车路线规划结果:
📍 起点: {origin}
📍 终点: {destination}
📏 总距离: {distance} 米 ({distance / 1000:.1f} 公里)
⏰ 预计时间: {duration} 秒 ({duration // 60} 分钟)
🚦 红绿灯数: {traffic_lights} 个"""

        steps = path.get("steps", [])
        if steps:
            result += f"\n\n📋 路线概要:"
            for i, step in enumerate(steps[:3], 1):
                road = step.get("road", "")
                step_distance = int(step.get("distance", 0))
                result += f"\n   {i}. {road} ({step_distance}米)"
            if len(steps) > 3:
                result += f"\n   ... 共 {len(steps)} 个路段"

        return result

    except Exception as e:
        logger.error(f"❌ 路径规划失败: {e}")
        return f"❌ 路径规划失败: {e}"


@tool(args_schema=GeocodeInput)
def gaode_geocode(address: str) -> str:
    """
    地理编码工具。
    将详细地址转换为经纬度坐标。
    适用于用户提供地址，需要获取坐标的场景。
    """
    logger.info(f"🔧 调用工具: gaode_geocode - 地址:{address}")
    params = {"address": address}

    try:
        data = GaodeAPI._request("geocode/geo", params)
        geocodes = data.get("geocodes", [])

        if not geocodes:
            logger.warning(f"⚠️ 未找到地址: {address}")
            return f"❌ 未找到地址: {address}"

        geo = geocodes[0]
        location = geo.get("location", "")
        formatted_address = geo.get("formatted_address", "")
        level = geo.get("level", "")

        logger.info(f"✅ 地理编码成功 - 坐标:{location}, 精度:{level}")

        result = f"""📍 地理编码结果:
🏠 地址: {formatted_address}
📌 经纬度: {location}
📊 精度等级: {level}"""

        return result

    except Exception as e:
        logger.error(f"❌ 地理编码失败: {e}")
        return f"❌ 地理编码失败: {e}"


@tool(args_schema=ReGeocodeInput)
def gaode_regeocode(location: str) -> str:
    """
    逆地理编码工具。
    将经纬度坐标转换为详细地址信息。
    适用于用户提供坐标，需要获取地址的场景。
    """
    logger.info(f"🔧 调用工具: gaode_regeocode - 坐标:{location}")
    params = {
        "location": location,
        "extensions": "all",
    }

    try:
        data = GaodeAPI._request("geocode/regeo", params)
        regeocode = data.get("regeocode", {})

        if not regeocode:
            logger.warning(f"⚠️ 未找到坐标对应的地址: {location}")
            return f"❌ 未找到坐标对应的地址: {location}"

        formatted_address = regeocode.get("formatted_address", "")
        address_component = regeocode.get("addressComponent", {})
        province = address_component.get("province", "")
        city = address_component.get("city", "")
        district = address_component.get("district", "")

        logger.info(f"✅ 逆地理编码成功 - 地址:{formatted_address}")

        pois = regeocode.get("pois", [])
        poi_info = ""
        if pois:
            nearby = pois[:3]
            poi_info = "\n\n🏪 附近POI:"
            for poi in nearby:
                poi_info += f"\n   - {poi.get('name', '')} ({poi.get('type', '')})"

        result = f"""📍 逆地理编码结果:
📌 坐标: {location}
🏠 完整地址: {formatted_address}
🗺️ 行政区划: {province} {city} {district}{poi_info}"""

        return result

    except Exception as e:
        logger.error(f"❌ 逆地理编码失败: {e}")
        return f"❌ 逆地理编码失败: {e}"


@tool(args_schema=POISearchInput)
def gaode_poi_search(keywords: str, location: Optional[str] = None, radius: int = 1000,
                     types: Optional[str] = None) -> str:
    """
    POI(兴趣点)搜索工具。
    根据关键词和位置搜索附近的餐厅、景点等。
    适用于用户搜索附近餐厅或特定类型店铺的场景。
    """
    logger.info(f"🔧 调用工具: gaode_poi_search - 关键词:{keywords}, 位置:{location or '北京'}")
    params = {
        "keywords": keywords,
        "radius": radius,
        "offset": 10,
        "extensions": "all",
    }

    if location:
        params["location"] = location
    else:
        params["city"] = "beijing"

    if types:
        params["types"] = types

    try:
        data = GaodeAPI._request("place/text", params)
        pois = data.get("pois", [])

        if not pois:
            logger.warning(f"⚠️ 未找到匹配的POI: {keywords}")
            return f"❌ 未找到匹配的POI: {keywords}"

        logger.info(f"✅ POI搜索成功 - 找到 {len(pois)} 个结果")

        result = f"🔍 POI搜索结果 (关键词: {keywords}):\n"
        for i, poi in enumerate(pois[:10], 1):
            name = poi.get("name", "")
            address = poi.get("address", "")
            distance = poi.get("distance", "")
            pname = poi.get("pname", "")
            cityname = poi.get("cityname", "")

            result += f"""
  {i}. {name}
     📍 地址: {address}
     📏 距离: {distance}米
     🏙️ 区域: {pname} {cityname}"""

        return result

    except Exception as e:
        logger.error(f"❌ POI搜索失败: {e}")
        return f"❌ POI搜索失败: {e}"


@tool(args_schema=DistanceInput)
def gaode_distance(origins: str, destinations: str) -> str:
    """
    距离测量工具。
    计算两点之间的直线距离和驾车距离。
    适用于估算用户到餐厅的距离。
    """
    logger.info(f"🔧 调用工具: gaode_distance - 起点:{origins}, 终点:{destinations}")
    params = {
        "origins": origins,
        "destination": destinations,
        "type": "1",
    }

    try:
        data = GaodeAPI._request("distance", params)
        results = data.get("results", [])

        if not results:
            logger.warning("⚠️ 距离计算失败")
            return "❌ 距离计算失败"

        result_item = results[0]
        distance = int(result_item.get("distance", 0))
        duration = int(result_item.get("duration", 0))

        logger.info(f"✅ 距离测量成功 - 距离:{distance}米, 时间:{duration}秒")

        result = f"""📏 距离测量结果:
📍 起点: {origins}
📍 终点: {destinations}
🚗 驾车距离: {distance} 米 ({distance / 1000:.1f} 公里)
⏰ 预计驾车时间: {duration} 秒 ({duration // 60} 分钟)"""

        return result

    except Exception as e:
        logger.error(f"❌ 距离测量失败: {e}")
        return f"❌ 距离测量失败: {e}"


# ==================== 工具列表 ====================

GAODE_TOOLS = [
    gaode_route_planning,
    gaode_geocode,
    gaode_regeocode,
    gaode_poi_search,
    gaode_distance,
]

# ==================== 测试代码 ====================

if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()

    logging.basicConfig(level=logging.INFO)

    print("=" * 50)
    print("🧪 测试高德地图工具")
    print("=" * 50)

    api_key = os.getenv("GAODE_API_KEY")
    if not api_key:
        print("❌ GAODE_API_KEY 未设置，请在.env中配置")
        exit(1)
    print(f"✅ GAODE_API_KEY: {api_key[:10]}...")

    print("\n📌 1. 测试地理编码:")
    result = gaode_geocode.invoke({"address": "北京市朝阳区望京SOHO"})
    print(result)

    print("\n📌 2. 测试POI搜索:")
    result = gaode_poi_search.invoke({"keywords": "川菜", "location": "116.481028,39.989643", "radius": 2000})
    print(result)

    print("\n📌 3. 测试距离测量:")
    result = gaode_distance.invoke({
        "origins": "116.481028,39.989643",
        "destinations": "116.465302,40.004717"
    })
    print(result)

    print("\n" + "=" * 50)
    print("✅ 测试完成!")