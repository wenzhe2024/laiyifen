from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import sqlite3
import logging
import yaml
from openai import OpenAI
import json
import requests

logger = logging.getLogger(__name__)

# 数据库路径
DB_PATH = Path(__file__).parent / "stores.db"

# 高德API配置
AMAP_KEY = "ea7d92eba924f59334e3219c574030cf"
AMAP_DRIVING_API = "https://restapi.amap.com/v3/direction/driving"

def get_config():
    """读取配置文件"""
    config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


class StoreTourService:
    """巡店规划服务"""
    
    def __init__(self):
        self.db_path = DB_PATH
        
        # 从config读取GPT配置
        config = get_config()
        gpt_config = config.get('ai_services', {}).get('gpt', {})
        api_key = gpt_config.get('api_key')
        
        if not api_key:
            raise ValueError("配置文件中未找到GPT API key")
        
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-5.2"
        
        logger.info(f"StoreTourService初始化完成，使用模型: {self.model}")
    
    def get_all_stores(self) -> List[Dict[str, Any]]:
        """获取所有门店列表"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, name, adname, business_area, address, location, 
                   store_level, revenue, decoration_style
            FROM stores
            ORDER BY name
        """)
        
        stores = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        logger.info(f"获取到 {len(stores)} 个门店")
        return stores
    
    def filter_stores(
        self,
        revenue_range: Optional[str] = None,
        store_level: Optional[str] = None,
        decoration_style: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        根据条件筛选门店
        
        Args:
            revenue_range: 营收规模 (如 "500-1000", "1000-2000", ">2000", "<500")
            store_level: 门店等级 (A/B/C/D)
            decoration_style: 装修风格
            
        Returns:
            筛选后的门店列表
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        conditions = []
        params = []
        
        # 营收筛选
        if revenue_range:
            if revenue_range == "<500":
                conditions.append("revenue < 500")
            elif revenue_range == "500-1000":
                conditions.append("revenue >= 500 AND revenue < 1000")
            elif revenue_range == "1000-2000":
                conditions.append("revenue >= 1000 AND revenue < 2000")
            elif revenue_range == ">2000":
                conditions.append("revenue >= 2000")
        
        # 门店等级筛选
        if store_level:
            conditions.append("store_level = ?")
            params.append(store_level)
        
        # 装修风格筛选
        if decoration_style:
            conditions.append("decoration_style = ?")
            params.append(decoration_style)
        
        # 构建查询
        query = """
            SELECT id, name, adname, business_area, address, location, 
                   store_level, revenue, decoration_style
            FROM stores
        """
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY name"
        
        cursor.execute(query, params)
        stores = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        logger.info(f"筛选后获取到 {len(stores)} 个门店")
        return stores
    
    def get_driving_info(self, origin: str, destination: str) -> Tuple[int, int]:
        """
        调用高德API获取两点间的驾车时间和距离
        
        Args:
            origin: 起点坐标 "经度,纬度"
            destination: 终点坐标 "经度,纬度"
            
        Returns:
            (距离(米), 时间(秒))
        """
        try:
            params = {
                'key': AMAP_KEY,
                'origin': origin,
                'destination': destination,
                'extensions': 'base'
            }
            
            response = requests.get(AMAP_DRIVING_API, params=params, timeout=5)
            data = response.json()
            
            if data.get('status') == '1' and data.get('route'):
                paths = data['route'].get('paths', [])
                if paths:
                    distance = int(paths[0].get('distance', 0))  # 米
                    duration = int(paths[0].get('duration', 0))  # 秒
                    return distance, duration
            
            # 如果API调用失败，使用简单估算（基于直线距离）
            logger.warning(f"高德API调用失败，使用估算值: {data}")
            return self._estimate_driving_info(origin, destination)
            
        except Exception as e:
            logger.error(f"调用高德API失败: {e}")
            return self._estimate_driving_info(origin, destination)
    
    def _estimate_driving_info(self, origin: str, destination: str) -> Tuple[int, int]:
        """
        根据直线距离估算驾车时间（备用方案）
        
        假设平均速度30km/h（城市道路）
        """
        try:
            import math
            
            o_lng, o_lat = map(float, origin.split(','))
            d_lng, d_lat = map(float, destination.split(','))
            
            # 计算直线距离（简化的haversine公式）
            R = 6371000  # 地球半径（米）
            lat1, lng1 = math.radians(o_lat), math.radians(o_lng)
            lat2, lng2 = math.radians(d_lat), math.radians(d_lng)
            
            dlat = lat2 - lat1
            dlng = lng2 - lng1
            
            a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
            c = 2 * math.asin(math.sqrt(a))
            distance = int(R * c)
            
            # 实际路程约为直线距离的1.3倍
            actual_distance = int(distance * 1.3)
            # 假设平均速度30km/h
            duration = int(actual_distance / 30000 * 3600)
            
            return actual_distance, duration
            
        except Exception as e:
            logger.error(f"估算距离失败: {e}")
            return 5000, 600  # 默认5km，10分钟
    
    def plan_tour_route(
        self,
        start_store: Dict[str, Any],
        candidate_stores: List[Dict[str, Any]],
        total_duration: int,
        duration_per_store: int
    ) -> List[Dict[str, Any]]:
        """
        使用贪心算法规划巡店路线
        
        Args:
            start_store: 出发门店
            candidate_stores: 候选门店列表
            total_duration: 总可用时间（分钟）
            duration_per_store: 每店停留时间（分钟）
            
        Returns:
            路线列表，每个元素包含门店信息和行程信息
        """
        route = []
        visited_ids = {start_store['id']}
        current_store = start_store
        remaining_time = total_duration * 60  # 转换为秒
        
        # 可访问的候选门店（排除出发门店）
        unvisited = [s for s in candidate_stores if s['id'] != start_store['id']]
        
        logger.info(f"开始路径规划: 总时间{total_duration}分钟，每店停留{duration_per_store}分钟")
        logger.info(f"出发门店: {start_store['name']}, 候选门店: {len(unvisited)}家")
        
        # 贪心算法：每次选择最近的未访问门店
        while unvisited and remaining_time > duration_per_store * 60:
            best_store = None
            best_distance = float('inf')
            best_duration = 0
            
            # 找到距离当前位置最近的门店
            for store in unvisited:
                distance, duration = self.get_driving_info(
                    current_store['location'],
                    store['location']
                )
                
                # 检查是否有足够时间（路程时间 + 停留时间）
                required_time = duration + duration_per_store * 60
                
                if required_time <= remaining_time and distance < best_distance:
                    best_store = store
                    best_distance = distance
                    best_duration = duration
            
            # 如果找不到可访问的门店，结束规划
            if best_store is None:
                break
            
            # 添加到路线中
            route.append({
                'store': best_store,
                'from_store': current_store,
                'distance': best_distance,
                'driving_time': best_duration,
                'stay_time': duration_per_store * 60
            })
            
            # 更新状态
            visited_ids.add(best_store['id'])
            unvisited = [s for s in unvisited if s['id'] not in visited_ids]
            current_store = best_store
            remaining_time -= (best_duration + duration_per_store * 60)
            
            logger.info(f"添加门店: {best_store['name']}, 距离: {best_distance}m, 驾车: {best_duration}s, 剩余时间: {remaining_time}s")
        
        logger.info(f"路径规划完成: 访问{len(route)}家门店")
        return route
    
    def format_route_plan(
        self,
        start_store: Dict[str, Any],
        route: List[Dict[str, Any]],
        start_time: str
    ) -> str:
        """
        格式化路线规划输出
        
        Args:
            start_store: 出发门店
            route: 规划好的路线
            start_time: 出发时间
            
        Returns:
            格式化的路线文本
        """
        lines = []
        lines.append("=" * 80)
        lines.append("巡店路线规划")
        lines.append("=" * 80)
        lines.append("")
        
        # 出发信息
        lines.append(f"【出发门店】")
        lines.append(f"门店：{start_store['name']}")
        lines.append(f"地址：{start_store['address']}")
        lines.append(f"出发时间：{start_time}")
        lines.append("")
        lines.append("-" * 80)
        lines.append("")
        
        # 路线详情
        total_driving_time = 0
        total_stay_time = 0
        current_time = start_time
        
        for i, leg in enumerate(route, 1):
            store = leg['store']
            distance_km = leg['distance'] / 1000
            driving_minutes = leg['driving_time'] // 60
            stay_minutes = leg['stay_time'] // 60
            
            total_driving_time += leg['driving_time']
            total_stay_time += leg['stay_time']
            
            lines.append(f"【第{i}站】")
            lines.append(f"{leg['from_store']['name']}")
            lines.append(f"  ↓")
            lines.append(f"  行驶距离：{distance_km:.1f}km")
            lines.append(f"  行驶时间：{driving_minutes}分钟")
            lines.append(f"  ↓")
            lines.append(f"{store['name']}")
            lines.append(f"地址：{store['address']}")
            lines.append(f"门店等级：{store['store_level']}级  |  年营收：{store['revenue']}万元")
            lines.append(f"停留时间：{stay_minutes}分钟")
            lines.append("")
        
        lines.append("=" * 80)
        lines.append("统计信息")
        lines.append("=" * 80)
        lines.append(f"门店访问数：{len(route)}家（不含出发门店）")
        lines.append(f"总行驶时间：{total_driving_time // 60}分钟")
        lines.append(f"总停留时间：{total_stay_time // 60}分钟")
        lines.append(f"总花费时间：{(total_driving_time + total_stay_time) // 60}分钟")
        lines.append("")
        
        return "\n".join(lines)
    
    def generate_simple_tour_plan(
        self,
        stores: List[Dict[str, Any]],
        start_store: Dict[str, Any],
        start_time: str,
        total_duration: int,
        duration_per_store: int
    ) -> str:
        """
        生成巡店路线规划
        
        Args:
            stores: 门店列表
            start_store: 出发门店
            start_time: 出发时间（如"09:00"）
            total_duration: 巡检总时长（分钟）
            duration_per_store: 每店停留时长（分钟）
            
        Returns:
            巡店路线规划文本
        """
        logger.info(f"生成巡店计划: {len(stores)}家门店, 从{start_store['name']}出发")
        
        # 使用贪心算法规划路线
        route = self.plan_tour_route(
            start_store=start_store,
            candidate_stores=stores,
            total_duration=total_duration,
            duration_per_store=duration_per_store
        )
        
        # 格式化输出
        plan_text = self.format_route_plan(
            start_store=start_store,
            route=route,
            start_time=start_time
        )
        
        logger.info("巡店规划生成成功")
        return plan_text


# 全局服务实例
store_tour_service = StoreTourService()
