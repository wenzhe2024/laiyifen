#!/usr/bin/env python3
"""
测试Scenario6的API接口
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_get_all_stores():
    """测试获取所有门店"""
    print("=" * 60)
    print("测试1: 获取所有门店")
    print("=" * 60)
    
    response = requests.get(f"{BASE_URL}/api/scenario6/stores")
    data = response.json()
    
    print(f"状态: {data['success']}")
    print(f"消息: {data['message']}")
    print(f"门店数量: {len(data['data']['stores'])}")
    print(f"前3家门店:")
    for store in data['data']['stores'][:3]:
        print(f"  - {store['name']} ({store['store_level']}级, {store['revenue']}万)")
    print()


def test_filter_stores():
    """测试筛选门店"""
    print("=" * 60)
    print("测试2: 筛选门店（D级，营收<500万）")
    print("=" * 60)
    
    payload = {
        "store_level": "D",
        "revenue_range": "<500"
    }
    
    response = requests.post(f"{BASE_URL}/api/scenario6/filter-stores", json=payload)
    data = response.json()
    
    print(f"状态: {data['success']}")
    print(f"消息: {data['message']}")
    print(f"筛选结果:")
    for store in data['data']['stores']:
        print(f"  - {store['name']} ({store['store_level']}级, {store['revenue']}万, {store['adname']})")
    print()


def test_generate_plan_by_filter():
    """测试基于筛选生成巡店计划"""
    print("=" * 60)
    print("测试3: 基于筛选生成巡店计划")
    print("=" * 60)
    
    # 先筛选
    filter_payload = {
        "store_level": "D",
        "revenue_range": "<500"
    }
    response = requests.post(f"{BASE_URL}/api/scenario6/filter-stores", json=filter_payload)
    stores = response.json()['data']['stores']
    
    # 选择前3家门店
    selected_store_ids = [s['id'] for s in stores[:3]]
    print(f"选择的门店ID: {selected_store_ids}")
    
    # 生成巡店计划
    plan_payload = {
        "store_ids": selected_store_ids,
        "start_time": "2026-01-13 14:00",
        "total_duration": 180,
        "duration_per_store": 40
    }
    
    response = requests.post(f"{BASE_URL}/api/scenario6/generate-plan-by-filter", json=plan_payload)
    data = response.json()
    
    print(f"状态: {data['success']}")
    print(f"消息: {data['message']}")
    print("\n巡店计划:")
    print(data['data']['plan'])
    print(f"\n路线点数量: {len(data['data']['route_points'])}")
    print()


def test_generate_plan_by_nl():
    """测试基于自然语言生成巡店计划"""
    print("=" * 60)
    print("测试4: 基于自然语言生成巡店计划（Text2SQL）")
    print("=" * 60)
    
    payload = {
        "query": "朝阳区门店等级为D类且年营收小于500万的门店",
        "start_time": "2026-01-13 13:00",
        "total_duration": 120,
        "duration_per_store": 30
    }
    
    response = requests.post(f"{BASE_URL}/api/scenario6/generate-plan-by-nl", json=payload)
    data = response.json()
    
    print(f"状态: {data['success']}")
    print(f"消息: {data['message']}")
    print(f"\n生成的SQL: {data['data']['sql']}")
    print(f"\n匹配的门店数量: {len(data['data']['stores'])}")
    print("\n巡店计划:")
    print(data['data']['plan'])
    print()


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("Scenario6 API 测试")
    print("=" * 60)
    print()
    
    try:
        test_get_all_stores()
        test_filter_stores()
        test_generate_plan_by_filter()
        test_generate_plan_by_nl()
        
        print("=" * 60)
        print("所有测试完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()

