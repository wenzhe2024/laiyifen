"""
场景6: AI巡店计划 Mock数据
"""

MOCK_STORES = [
    {"id": 1, "name": "来伊份南京东路旗舰店", "level": "A", "revenue": "high", "style": "modern", "region": "shanghai", "address": "上海市黄浦区南京东路123号"},
    {"id": 2, "name": "来伊份陆家嘴店", "level": "A", "revenue": "high", "style": "modern", "region": "shanghai", "address": "上海市浦东新区陆家嘴环路456号"},
    {"id": 3, "name": "来伊份人民广场店", "level": "B", "revenue": "medium", "style": "classic", "region": "shanghai", "address": "上海市黄浦区人民广场789号"},
    {"id": 4, "name": "来伊份徐家汇店", "level": "A", "revenue": "high", "style": "modern", "region": "shanghai", "address": "上海市徐汇区徐家汇路321号"},
    {"id": 5, "name": "来伊份静安寺店", "level": "B", "revenue": "medium", "style": "simple", "region": "shanghai", "address": "上海市静安区南京西路654号"},
    {"id": 6, "name": "来伊份五角场店", "level": "B", "revenue": "medium", "style": "modern", "region": "shanghai", "address": "上海市杨浦区五角场路987号"},
    {"id": 7, "name": "来伊份西湖店", "level": "A", "revenue": "high", "style": "classic", "region": "hangzhou", "address": "杭州市西湖区西湖路111号"},
    {"id": 8, "name": "来伊份武林广场店", "level": "B", "revenue": "medium", "style": "modern", "region": "hangzhou", "address": "杭州市下城区武林广场222号"},
    {"id": 9, "name": "来伊份观前街店", "level": "A", "revenue": "high", "style": "classic", "region": "suzhou", "address": "苏州市姑苏区观前街333号"},
    {"id": 10, "name": "来伊份金鸡湖店", "level": "B", "revenue": "medium", "style": "modern", "region": "suzhou", "address": "苏州市工业园区金鸡湖路444号"},
    {"id": 11, "name": "来伊份七宝老街店", "level": "C", "revenue": "low", "style": "classic", "region": "shanghai", "address": "上海市闵行区七宝老街555号"},
    {"id": 12, "name": "来伊份虹桥天地店", "level": "A", "revenue": "high", "style": "modern", "region": "shanghai", "address": "上海市长宁区虹桥路666号"}
]

def get_filtered_stores(revenue_scale=None, store_level=None, decoration_style=None, region=None):
    """筛选门店"""
    filtered = MOCK_STORES
    
    if revenue_scale:
        filtered = [s for s in filtered if s["revenue"] == revenue_scale]
    
    if store_level:
        filtered = [s for s in filtered if s["level"] == store_level]
    
    if decoration_style:
        filtered = [s for s in filtered if s["style"] == decoration_style]
    
    if region:
        filtered = [s for s in filtered if s["region"] == region]
    
    return filtered

