"""
AI服务测试脚本
用于测试所有AI服务是否正常工作
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from services import ai_manager
from config import config

async def test_service(service_name: str):
    """测试单个服务"""
    print(f"\n{'='*60}")
    print(f"测试 {service_name.upper()} 服务")
    print(f"{'='*60}")
    
    try:
        service = ai_manager.get_service(service_name)
        
        # 测试简单的文本生成
        test_prompt = "请用一句话介绍来伊份公司。"
        print(f"发送测试请求: {test_prompt}")
        
        result = await service.generate_text(
            prompt=test_prompt,
            temperature=0.7,
            max_tokens=100
        )
        
        print(f"✅ {service_name.upper()} 服务正常")
        print(f"响应内容: {result[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ {service_name.upper()} 服务异常: {str(e)}")
        return False

async def test_all_services():
    """测试所有可用服务"""
    print("\n" + "="*60)
    print("开始测试AI服务")
    print("="*60)
    
    available_services = ai_manager.get_available_services()
    
    if not available_services:
        print("❌ 没有配置任何AI服务")
        print("请在 config/config.yaml 中配置至少一个AI服务的API密钥")
        return
    
    print(f"发现 {len(available_services)} 个已配置的服务: {', '.join(available_services)}")
    
    results = {}
    for service_name in available_services:
        results[service_name] = await test_service(service_name)
    
    # 打印测试总结
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    for service_name, status in results.items():
        status_icon = "✅" if status else "❌"
        status_text = "正常" if status else "异常"
        print(f"{status_icon} {service_name.upper()}: {status_text}")
    
    success_count = sum(1 for s in results.values() if s)
    total_count = len(results)
    
    print(f"\n成功: {success_count}/{total_count}")
    
    if success_count == total_count:
        print("\n🎉 所有服务测试通过！")
    elif success_count > 0:
        print("\n⚠️  部分服务测试通过")
    else:
        print("\n❌ 所有服务测试失败，请检查配置")

def main():
    """主函数"""
    try:
        asyncio.run(test_all_services())
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
    except Exception as e:
        print(f"\n测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

