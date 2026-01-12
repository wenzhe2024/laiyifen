#!/usr/bin/env python3
"""
获取北京地区来伊份门店信息
通过高德地图API获取所有门店数据并保存为JSON
"""

import requests
import json
import time
from pathlib import Path

# 高德地图API配置
AMAP_KEY = "ea7d92eba924f59334e3219c574030cf"
BASE_URL = "https://restapi.amap.com/v3/place/text"

def fetch_stores(page=1):
    """
    获取指定页的门店数据
    
    Args:
        page: 页码
        
    Returns:
        API响应数据
    """
    params = {
        "key": AMAP_KEY,
        "keywords": "来伊份",
        "city": "北京",
        "citylimit": "true",
        "offset": 25,  # 每页25条
        "page": page,
        "extensions": "all"
    }
    
    try:
        print(f"正在获取第 {page} 页数据...")
        # 禁用代理
        response = requests.get(BASE_URL, params=params, timeout=10, proxies={"http": None, "https": None})
        response.raise_for_status()
        data = response.json()
        return data
    except Exception as e:
        print(f"获取第 {page} 页数据失败: {e}")
        return None


def get_all_stores():
    """
    获取所有门店数据（分页获取）
    
    Returns:
        所有门店数据列表
    """
    all_stores = []
    page = 1
    
    while True:
        # 获取当前页数据
        data = fetch_stores(page)
        
        if not data:
            print("API请求失败，停止获取")
            break
        
        # 检查状态
        if data.get("status") != "1":
            print(f"API返回错误: {data.get('info')}")
            break
        
        # 获取POI数据
        pois = data.get("pois", [])
        
        if not pois:
            print(f"第 {page} 页没有数据，已获取所有门店")
            break
        
        # 添加到结果列表
        all_stores.extend(pois)
        print(f"第 {page} 页获取了 {len(pois)} 个门店")
        
        # 检查是否还有更多数据
        count = int(data.get("count", 0))
        if count < 25:  # 如果本页数据少于25条，说明是最后一页
            print("已是最后一页")
            break
        
        page += 1
        time.sleep(0.5)  # 避免请求过快
    
    return all_stores


def save_stores_to_json(stores, filename="beijing_stores.json"):
    """
    保存门店数据到JSON文件
    
    Args:
        stores: 门店数据列表
        filename: 文件名
    """
    output_path = Path(__file__).parent / filename
    
    # 构建保存数据
    save_data = {
        "city": "北京",
        "total_count": len(stores),
        "fetch_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "stores": stores
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(save_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 门店数据已保存到: {output_path}")
    print(f"   共 {len(stores)} 个门店")
    print(f"   文件大小: {output_path.stat().st_size / 1024:.2f} KB")


def main():
    """主函数"""
    print("="*60)
    print("开始获取北京地区来伊份门店信息")
    print("="*60)
    print()
    
    # 获取所有门店
    stores = get_all_stores()
    
    if not stores:
        print("\n❌ 未获取到任何门店数据")
        return
    
    print(f"\n总共获取到 {len(stores)} 个门店")
    
    # 打印部分门店信息作为示例
    print("\n门店信息示例：")
    for i, store in enumerate(stores[:3], 1):
        print(f"\n{i}. {store.get('name', 'N/A')}")
        print(f"   地址: {store.get('address', 'N/A')}")
        print(f"   电话: {store.get('tel', 'N/A')}")
        print(f"   位置: {store.get('location', 'N/A')}")
    
    # 保存到JSON文件
    save_stores_to_json(stores)
    
    print("\n" + "="*60)
    print("门店数据获取完成！")
    print("="*60)


if __name__ == "__main__":
    main()

