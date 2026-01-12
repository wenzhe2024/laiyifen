#!/usr/bin/env python3
"""
后端服务测试启动脚本
"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

print("="*60)
print("来伊份智能招标系统 - 后端服务")
print("="*60)
print()

# 检查依赖
print("检查依赖...")
try:
    import fastapi
    import uvicorn
    import aiohttp
    print("✅ 所有依赖已安装")
except ImportError as e:
    print(f"❌ 缺少依赖: {e}")
    print("请运行: pip install -r requirements.txt")
    sys.exit(1)

print()
print("启动服务...")
print("访问地址:")
print("  - API: http://localhost:8000")
print("  - 文档: http://localhost:8000/docs")
print()
print("按 Ctrl+C 停止服务")
print("="*60)
print()

# 导入并启动应用
if __name__ == "__main__":
    from main import app
    import uvicorn
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

