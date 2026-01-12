"""
简单的文件存储测试
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from scenarios.scenario4_image_generation.service import FileStorage

async def test():
    """测试文件存储"""
    print("测试 Scenario4 文件存储...")
    
    storage = FileStorage()
    
    # 创建测试图片（1x1透明PNG）
    test_image = bytes.fromhex(
        '89504e470d0a1a0a0000000d494844520000000100000001'
        '08060000001f15c4890000000d49444154789c6364000000'
        '020001e221bc330000000049454e44ae426082'
    )
    
    # 保存测试文件
    file_id = await storage.save_file(test_image, "test_product.png", "product")
    print(f"✓ 成功保存文件，ID: {file_id}")
    
    # 获取文件路径
    file_path = storage.get_file_path(file_id)
    print(f"✓ 文件路径: {file_path}")
    
    # 删除文件
    storage.delete_file(file_id)
    print(f"✓ 文件已删除")
    
    print("\n✓ 所有测试通过！")

if __name__ == "__main__":
    asyncio.run(test())

