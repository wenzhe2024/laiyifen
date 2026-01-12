"""
测试scenario8服务
"""
import sys
from pathlib import Path

# 添加backend路径
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from scenarios.scenario8_store_evaluation.service import StoreEvaluationService

def test_service():
    """测试门店评价服务"""
    print("=== 测试门店评价服务 ===\n")
    
    # 初始化服务
    service = StoreEvaluationService()
    
    # 测试1: 获取门店列表
    print("1. 测试获取门店列表")
    stores = service.get_stores_list()
    print(f"   成功加载 {len(stores)} 家门店")
    if stores:
        print(f"   第一家门店: {stores[0]['name']}, 得分: {stores[0]['score']}, 等级: {stores[0]['level']}")
    print()
    
    # 测试2: 获取门店详情
    print("2. 测试获取门店详情")
    if stores:
        store_detail = service.get_store_detail(1)
        if store_detail:
            print(f"   门店名称: {store_detail['name']}")
            print(f"   综合得分: {store_detail['score']}")
            print(f"   门店等级: {store_detail['level']}")
            print(f"   各维度得分: {store_detail['metrics']}")
    print()
    
    # 测试3: 获取统计信息
    print("3. 测试获取统计信息")
    stats = service.get_statistics()
    print(f"   总门店数: {stats['total_stores']}")
    print(f"   A级门店: {stats['a_level_count']} ({stats['a_level_percent']}%)")
    print(f"   B级门店: {stats['b_level_count']} ({stats['b_level_percent']}%)")
    print(f"   C级门店: {stats['c_level_count']} ({stats['c_level_percent']}%)")
    print(f"   平均得分: {stats['average_score']}")
    print()
    
    print("=== 所有测试通过 ===")

if __name__ == "__main__":
    test_service()

