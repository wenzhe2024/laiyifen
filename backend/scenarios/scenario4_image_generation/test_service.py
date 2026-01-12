"""
测试Scenario4图片生成功能
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from scenarios.scenario4_image_generation.service import ImageGenerationService, FileStorage

async def test_prompt_generation():
    """测试Prompt生成功能"""
    print("=" * 50)
    print("测试 Prompt 生成")
    print("=" * 50)
    
    service = ImageGenerationService()
    
    # 测试数据
    product_features = "香辣牛肉干，选用优质牛肉制作，口感香辣鲜美，富含蛋白质"
    scenes = ["日常生活场景", "户外休闲场景"]
    audiences = ["年轻潮流人群"]
    
    try:
        prompts = await service.generate_prompts_with_gpt(
            product_features,
            scenes,
            audiences
        )
        
        print(f"\n✓ 成功生成 {len(prompts)} 个prompts\n")
        
        for i, prompt in enumerate(prompts, 1):
            print(f"\n--- Prompt {i} ---")
            print(prompt[:200] + "..." if len(prompt) > 200 else prompt)
        
        return True
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        return False


async def test_file_storage():
    """测试文件存储功能"""
    print("\n" + "=" * 50)
    print("测试文件存储")
    print("=" * 50)
    
    storage = FileStorage()
    
    # 创建测试图片（1x1透明PNG）- 正确的十六进制
    test_image = bytes.fromhex(
        '89504e470d0a1a0a0000000d494844520000000100000001'
        '08060000001f15c4890000000d49444154789c6364000000'
        '020001e221bc330000000049454e44ae426082'
    )
    
    try:
        # 保存测试文件
        file_id = await storage.save_file(test_image, "test_product.png", "product")
        print(f"\n✓ 成功保存文件，ID: {file_id}")
        
        # 获取文件路径
        file_path = storage.get_file_path(file_id)
        print(f"✓ 文件路径: {file_path}")
        
        # 删除文件
        storage.delete_file(file_id)
        print(f"✓ 文件已删除")
        
        return True
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        return False


async def main():
    """运行所有测试"""
    print("\n" + "=" * 50)
    print("Scenario4 功能测试")
    print("=" * 50 + "\n")
    
    results = []
    
    # 测试1: 文件存储
    result1 = await test_file_storage()
    results.append(("文件存储", result1))
    
    # 测试2: Prompt生成（需要GPT API key）
    print("\n注意: Prompt生成测试需要有效的GPT API key")
    confirm = input("是否继续测试Prompt生成? (y/n): ")
    
    if confirm.lower() == 'y':
        result2 = await test_prompt_generation()
        results.append(("Prompt生成", result2))
    
    # 总结
    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
    
    print("\n")


if __name__ == "__main__":
    asyncio.run(main())

