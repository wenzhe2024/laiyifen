#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deep Research Agent 接口测试脚本
"""
import requests
import json
import time

# 配置
API_URL = "http://localhost:8000/api/scenario1/deep-research"

def test_deep_research(question: str):
    """测试深度研究接口"""
    print("=" * 80)
    print("Deep Research Agent 接口测试")
    print("=" * 80)
    print(f"\n研究问题: {question}\n")
    print("发送请求...")
    
    start_time = time.time()
    
    try:
        response = requests.post(
            API_URL,
            json={"question": question},
            headers={
                "Content-Type": "application/json",
                "accept": "application/json"
            },
            timeout=120  # 2分钟超时
        )
        
        elapsed_time = time.time() - start_time
        
        print(f"✅ 请求完成 (耗时: {elapsed_time:.2f}秒)")
        print(f"状态码: {response.status_code}\n")
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get("success"):
                data = result.get("data", {})
                
                print("=" * 80)
                print("研究结果摘要")
                print("=" * 80)
                print(f"状态: {data.get('status')}")
                print(f"信息源数量: {data.get('sources_count')}")
                print(f"迭代次数: {data.get('iterations')}")
                print(f"\n研究日志:")
                
                for log in data.get("research_log", []):
                    step = log.get("step")
                    print(f"  - {step}")
                    if "queries" in log:
                        print(f"    查询: {log['queries']}")
                    if "sources_found" in log:
                        print(f"    找到: {log['sources_found']} 个信息源")
                    if "is_sufficient" in log:
                        print(f"    信息充分: {log['is_sufficient']}")
                
                print("\n" + "=" * 80)
                print("研究报告")
                print("=" * 80)
                print(data.get("report", ""))
                
                print("\n" + "=" * 80)
                print("信息源列表")
                print("=" * 80)
                for i, source in enumerate(data.get("sources", [])[:5], 1):  # 只显示前5个
                    print(f"\n[{i}] {source.get('title')}")
                    print(f"    URL: {source.get('url')}")
                    print(f"    评分: {source.get('score', 0):.2f}")
                    print(f"    摘要: {source.get('content', '')[:100]}...")
                
                print("\n" + "=" * 80)
                print("测试成功 ✅")
                print("=" * 80)
                
                # 保存完整结果到文件
                with open("/tmp/deep_research_result.json", "w", encoding="utf-8") as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)
                print("\n完整结果已保存到: /tmp/deep_research_result.json")
                
            else:
                print("❌ 请求失败:")
                print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"❌ HTTP错误 {response.status_code}:")
            print(response.text)
            
    except requests.exceptions.Timeout:
        print("❌ 请求超时（超过120秒）")
    except requests.exceptions.RequestException as e:
        print(f"❌ 请求失败: {e}")
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # 测试问题列表
    test_questions = [
        "来伊份零食品牌的市场定位是什么？",
        # "2024年中国零食行业的发展趋势？",
        # "健康零食市场的消费者需求有哪些？"
    ]
    
    for question in test_questions:
        test_deep_research(question)
        print("\n\n")

