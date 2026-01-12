#!/usr/bin/env python3
"""
测试巡店路径规划API
"""

import requests
import json

API_BASE = "http://localhost:8000"

def test_route_planning():
    """测试路径规划"""
    print("=" * 60)
    print("测试巡店路径规划")
    print("=" * 60)
    print()
    
    # 1. 先筛选门店
    print("1. 筛选D级门店...")
    filter_response = requests.post(
        f"{API_BASE}/api/scenario6/filter-stores",
        json={"store_level": "D"}
    )
    
    stores = filter_response.json()['data']['stores']
    print(f"   筛选到 {len(stores)} 家门店")
    print()
    
    # 2. 选择出发门店和目标门店
    start_store_id = stores[0]['id']
    target_store_ids = [s['id'] for s in stores[:5]]  # 选择前5家
    
    print(f"2. 出发门店: {stores[0]['name']}")
    print(f"   目标门店: {len(target_store_ids)} 家")
    for store in stores[:5]:
        print(f"   - {store['name']} ({store['adname']})")
    print()
    
    # 3. 生成路径规划
    print("3. 生成路径规划...")
    plan_response = requests.post(
        f"{API_BASE}/api/scenario6/generate-simple-plan",
        json={
            "store_ids": target_store_ids,
            "start_store_id": start_store_id,
            "start_time": "09:00",
            "total_duration": 240,  # 4小时
            "duration_per_store": 30  # 每店30分钟
        }
    )
    
    if plan_response.status_code == 200:
        result = plan_response.json()
        print()
        print("=" * 60)
        print("路径规划结果")
        print("=" * 60)
        print(result['data']['plan'])
    else:
        print(f"   错误: {plan_response.status_code}")
        print(f"   详情: {plan_response.text}")


if __name__ == "__main__":
    test_route_planning()

