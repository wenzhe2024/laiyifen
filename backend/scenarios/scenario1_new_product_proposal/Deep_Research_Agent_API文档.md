# Deep Research Agent API 文档

## 接口概述

Deep Research Agent（深度研究代理）是一个基于AI和全网搜索的智能研究助手，能够针对用户提出的问题进行深度调研，并生成专业的研究报告。

---

## 接口信息

### 基本信息
- **接口名称**: Deep Research Agent
- **请求方法**: `POST`
- **接口路径**: `/api/scenario1/deep-research`
- **Content-Type**: `application/json`
- **响应格式**: `JSON`

### 服务器地址
- 开发环境: `http://localhost:8000`
- 完整URL: `http://localhost:8000/api/scenario1/deep-research`

---

## 请求参数

### Request Body (JSON)

| 参数名 | 类型 | 必填 | 说明 | 示例 |
|--------|------|------|------|------|
| question | string | 是 | 用户提出的研究问题 | "2024年中国零食行业的发展趋势是什么？" |

### 请求示例

```json
{
  "question": "2024年中国零食行业的发展趋势是什么？"
}
```

---

## 响应参数

### 响应格式

```json
{
  "success": boolean,
  "message": string,
  "data": {
    "status": "success",
    "question": string,
    "report": string,
    "sources_count": number,
    "iterations": number,
    "research_log": array,
    "sources": array
  }
}
```

### 响应字段说明

| 字段路径 | 类型 | 说明 |
|---------|------|------|
| success | boolean | 请求是否成功 |
| message | string | 响应消息 |
| data.status | string | 研究状态：success/error |
| data.question | string | 原始问题 |
| data.report | string | 完整的研究报告（Markdown格式） |
| data.sources_count | number | 收集的信息源数量 |
| data.iterations | number | 研究迭代次数 |
| data.research_log | array | 研究过程日志 |
| data.sources | array | 信息源列表 |

### 成功响应示例

```json
{
  "success": true,
  "message": "研究完成，共收集 15 个信息源",
  "data": {
    "status": "success",
    "question": "2024年中国零食行业的发展趋势是什么？",
    "report": "# 2024年中国零食行业发展趋势研究报告\n\n## 执行摘要\n\n2024年中国零食行业呈现以下主要趋势...\n\n## 详细分析\n\n### 1. 健康化趋势\n...\n\n### 2. 品质化升级\n...\n\n## 关键发现\n\n1. 市场规模持续增长...\n2. 消费者偏好变化...\n\n## 结论和建议\n\n...",
    "sources_count": 15,
    "iterations": 2,
    "research_log": [
      {
        "step": "planning",
        "content": {
          "main_topics": ["零食行业市场规模", "消费趋势", "竞争格局"],
          "search_queries": [
            "2024中国零食行业市场规模",
            "零食消费趋势分析",
            "零食行业发展报告"
          ],
          "key_aspects": ["市场规模", "消费者行为", "产品创新"]
        }
      },
      {
        "step": "search_iteration_1",
        "queries": [
          "2024中国零食行业市场规模",
          "零食消费趋势分析",
          "零食行业发展报告"
        ],
        "sources_found": 10
      },
      {
        "step": "analysis_iteration_1",
        "is_sufficient": false,
        "reason": "需要更多关于竞争格局的信息"
      },
      {
        "step": "search_iteration_2",
        "queries": [
          "零食行业竞争格局分析",
          "主要零食品牌市场份额"
        ],
        "sources_found": 5
      },
      {
        "step": "analysis_iteration_2",
        "is_sufficient": true,
        "reason": "信息已经充分，可以生成报告"
      }
    ],
    "sources": [
      {
        "title": "2024年中国零食行业发展报告",
        "url": "https://example.com/report1",
        "content": "根据最新数据显示，2024年中国零食行业市场规模达到...",
        "score": 0.95
      },
      {
        "title": "零食消费趋势分析",
        "url": "https://example.com/report2",
        "content": "消费者对健康零食的需求不断增加...",
        "score": 0.92
      }
    ]
  }
}
```

### 错误响应示例

```json
{
  "success": false,
  "message": "深度研究失败",
  "data": null,
  "detail": "错误详情信息"
}
```

---

## 工作流程

### 1. Planning（规划阶段）
系统根据用户问题生成研究计划：
- 识别主要研究主题
- 生成3-5个搜索查询
- 确定关键研究方面

### 2. Search & Collection（搜索收集阶段）
使用Tavily API进行全网搜索：
- 执行多个搜索查询
- 收集相关信息源
- 提取关键内容

### 3. Analysis（分析阶段）
评估信息充分性：
- 检查信息源数量（最少5个）
- 分析覆盖范围
- 决定是否需要继续搜索

### 4. Iteration（迭代阶段）
如果信息不足：
- 生成新的搜索查询
- 继续收集信息
- 最多迭代3次

### 5. Report Generation（报告生成阶段）
生成完整研究报告：
- 执行摘要
- 详细分析
- 关键发现
- 结论和建议
- 参考信息源

---

## 使用示例

### cURL 示例

```bash
curl -X POST "http://localhost:8000/api/scenario1/deep-research" \
  -H "Content-Type: application/json" \
  -H "accept: application/json" \
  -d '{
    "question": "2024年中国零食行业的发展趋势是什么？"
  }'
```

### Python 示例

```python
import requests
import json

url = "http://localhost:8000/api/scenario1/deep-research"
headers = {
    "Content-Type": "application/json",
    "accept": "application/json"
}
data = {
    "question": "2024年中国零食行业的发展趋势是什么？"
}

response = requests.post(url, headers=headers, json=data)
result = response.json()

if result["success"]:
    print("研究成功！")
    print(f"信息源数量: {result['data']['sources_count']}")
    print(f"迭代次数: {result['data']['iterations']}")
    print("\n研究报告:")
    print(result['data']['report'])
else:
    print("研究失败:", result.get("detail"))
```

### JavaScript (Axios) 示例

```javascript
const axios = require('axios');

const url = 'http://localhost:8000/api/scenario1/deep-research';
const data = {
  question: '2024年中国零食行业的发展趋势是什么？'
};

axios.post(url, data)
  .then(response => {
    if (response.data.success) {
      console.log('研究成功！');
      console.log(`信息源数量: ${response.data.data.sources_count}`);
      console.log(`迭代次数: ${response.data.data.iterations}`);
      console.log('\n研究报告:');
      console.log(response.data.data.report);
    }
  })
  .catch(error => {
    console.error('请求失败:', error);
  });
```

---

## APIPost 测试指南

### 步骤1: 创建新请求

1. 打开APIPost
2. 创建新的POST请求
3. 输入URL: `http://localhost:8000/api/scenario1/deep-research`

### 步骤2: 配置请求头

在 Headers 标签页添加：
```
Content-Type: application/json
accept: application/json
```

### 步骤3: 配置请求体

选择 Body → raw → JSON，输入：

```json
{
  "question": "2024年中国零食行业的发展趋势是什么？"
}
```

### 步骤4: 发送请求

点击 "发送" 按钮，等待响应（可能需要10-30秒）

### 步骤5: 查看响应

- 响应状态码应为 200
- 响应体包含完整的研究报告
- 查看 `data.report` 字段获取Markdown格式的报告

### 更多测试问题示例

```json
// 示例1: 市场分析
{
  "question": "中国高端零食市场的消费者画像是什么？"
}

// 示例2: 竞争分析
{
  "question": "来伊份相比三只松鼠的竞争优势在哪里？"
}

// 示例3: 产品开发
{
  "question": "2024年最受欢迎的零食品类有哪些？"
}

// 示例4: 趋势预测
{
  "question": "未来5年零食行业会有哪些创新趋势？"
}
```

---

## 技术特性

### 1. 智能规划
- 使用GPT-4o分析问题
- 自动生成多维度搜索策略
- 识别关键研究方向

### 2. 全网搜索
- 基于Tavily API
- 深度搜索模式（advanced）
- 每次搜索最多5个结果

### 3. 迭代优化
- 自动评估信息充分性
- 动态生成新搜索查询
- 最多迭代3次

### 4. 专业报告
- Markdown格式
- 结构化内容
- 包含引用来源

---

## 性能指标

| 指标 | 数值 |
|------|------|
| 最小信息源 | 5个 |
| 最大迭代次数 | 3次 |
| 平均响应时间 | 15-30秒 |
| 报告字数 | 1000-3000字 |
| 搜索深度 | Advanced |

---

## 错误码说明

| HTTP状态码 | 说明 | 解决方案 |
|-----------|------|---------|
| 200 | 成功 | - |
| 400 | 请求参数错误 | 检查question字段 |
| 500 | 服务器错误 | 查看错误详情，检查API配置 |

---

## 注意事项

1. **响应时间**: 深度研究需要多次搜索和AI分析，请耐心等待（通常15-30秒）
2. **问题质量**: 问题越具体明确，研究结果越精准
3. **API限制**: Tavily API有调用频率限制，请合理使用
4. **中文支持**: 完全支持中文问题和报告生成
5. **报告格式**: 报告使用Markdown格式，可直接渲染显示

---

## 配置要求

### 环境变量

需要在 `config/config.yaml` 中配置：
```yaml
ai_services:
  gpt:
    api_key: "your-openai-api-key"
    model: "gpt-4o"
```

### API密钥

- **Tavily API Key**: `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` (已内置)
- **OpenAI API Key**: 需在配置文件中设置

---

## 更新日志

### Version 1.0.0 (2026-01-12)
- ✅ 初始版本发布
- ✅ 实现智能规划功能
- ✅ 集成Tavily搜索API
- ✅ 支持迭代研究
- ✅ 生成专业研究报告
- ✅ 完整的日志记录

---

## 联系支持

如有问题，请查看：
- 后端日志: 查看服务器控制台输出
- API文档: 本文档
- 测试报告: 使用APIPost进行测试

---

**最后更新**: 2026-01-12  
**版本**: 1.0.0  
**状态**: ✅ 可用

