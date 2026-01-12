# Scenario1 新品提案报告 - 完整实现说明

## 📋 功能概述

Scenario1 新品提案报告模块已完整实现以下功能：

### 1. Excel内容提取
- ✅ 支持多个Excel文件（.xlsx / .xls）上传
- ✅ 智能字段映射（规则匹配 + 模糊匹配）
- ✅ 自动提取8个核心字段
- ✅ 容错机制（缺失字段标记为"待确认"）

### 2. Deep Research Agent
- ✅ 四大组件（Planner、Searcher、Evaluator、Synthesizer）
- ✅ Tavily API集成（网页深度搜索）
- ✅ 多轮迭代搜索（最多5轮）
- ✅ 智能评估和补充搜索
- ✅ 专业报告合成

### 3. 完整报告生成
- ✅ 项目信息（从Excel提取）
- ✅ 五看分析（Deep Research生成）
- ✅ STP分析（Deep Research生成）
- ✅ 4P分析（基于上下文生成）

---

## 🏗️ 技术架构

```
用户上传Excel文件
    ↓
[ExcelExtractor]
 - 解析Excel（openpyxl/xlrd）
 - 字段智能映射
 - 数据提取和清洗
    ↓
提取8个核心字段
 - 产品名称、产品编号、一品多商类型
 - 品类、原SAP分类、SPU类型
 - 价格、渠道
    ↓
[DeepResearchAgent] 并行研究9个维度
    ↓
┌──────────────────────────────────────┐
│ Planner: 制定搜索计划                  │
│  - 分解查询为多个步骤                   │
│  - 生成搜索关键词                       │
│  - 定义期望信息                         │
└──────────────────────────────────────┘
    ↓
┌──────────────────────────────────────┐
│ Searcher: 执行搜索（Tavily API）        │
│  - 并发搜索多个关键词                   │
│  - 提取搜索结果                         │
│  - 缓存机制                            │
└──────────────────────────────────────┘
    ↓
┌──────────────────────────────────────┐
│ Evaluator: 评估结果质量                │
│  - 完整度评分                          │
│  - 质量评分                            │
│  - 决定下一步行动                       │
└──────────────────────────────────────┘
    ↓
    是否需要补充搜索？
    ├─ 是 → 返回Searcher（最多5轮）
    └─ 否 → 进入Synthesizer
    ↓
┌──────────────────────────────────────┐
│ Synthesizer: 合成报告                 │
│  - 聚合所有搜索结果                     │
│  - 使用GPT生成专业分析                  │
│  - 300-500字结构化内容                 │
└──────────────────────────────────────┘
    ↓
输出完整报告（JSON）
```

---

## 📂 文件结构

```
backend/scenarios/scenario1_new_product_proposal/
├── excel_extractor.py         # Excel提取器
├── deep_research_agent.py     # Deep Research Agent核心
├── service.py                 # 服务层（整合所有功能）
├── mock_data.py               # Mock数据
├── prompts.txt                # AI提示词模板
└── test_scenario1.py          # 测试脚本
```

---

## 🔑 核心类说明

### 1. ExcelExtractor

**功能**：从Excel文件中智能提取产品信息

**关键方法**：
- `extract_from_files(file_paths)`: 从多个文件提取
- `_build_field_mapping(headers)`: 建立字段映射
- `_similarity(s1, s2)`: 计算字符串相似度

**字段映射**：
```python
{
    "product_name": ["产品名称", "商品名称", "品名", "产品"...],
    "product_code": ["产品编号", "商品编号", "编号"...],
    "multi_supplier_type": ["一品多商类型", "供应商类型"...],
    "category": ["品类", "类别", "分类"...],
    "sap_category": ["原SAP分类", "SAP分类"...],
    "spu_type": ["SPU类型", "类型", "产品类型"...],
    "price": ["价格", "单价", "零售价"...],
    "channel": ["渠道", "销售渠道"...]
}
```

### 2. DeepResearchAgent

**功能**：执行深度市场研究

**四大组件**：

#### Planner（规划器）
- 输入：Query、维度、产品信息
- 输出：结构化搜索计划（JSON）
- 示例：
```json
{
  "dimension": "看行业",
  "steps": [
    {
      "step": 1,
      "goal": "了解饼干行业整体规模",
      "search_queries": [
        "中国饼干市场规模 2025",
        "曲奇饼干市场份额"
      ],
      "expected_info": ["市场规模数据", "增长率"]
    }
  ]
}
```

#### Searcher（搜索器）
- 使用Tavily API执行搜索
- 并发处理多个查询
- 缓存机制（避免重复搜索）
- 参数：
  - `search_depth`: "advanced"
  - `max_results`: 5-10
  - `include_answer`: True（包含AI总结）

#### Evaluator（评估器）
- 评估信息完整度
- 评估信息质量
- 决定是否继续搜索
- 生成补充查询

#### Synthesizer（合成器）
- 整合所有搜索结果
- 调用GPT-4生成专业报告
- 300-500字结构化内容

### 3. NewProductProposalService

**功能**：整合Excel提取和Deep Research

**关键方法**：
- `extract_from_files()`: Excel提取
- `generate_report()`: 生成完整报告
- `_research_dimension()`: 研究单个维度
- `_generate_4p_*()`: 生成4P策略

**工作流**：
1. 提取Excel → project_info
2. Deep Research五看 → five_views
3. Deep Research STP → stp_info（基于五看）
4. 生成4P → four_p（基于五看和STP）

---

## 🚀 使用方法

### 1. 配置Tavily API Key

编辑 `backend/config/config.yaml`：

```yaml
tavily:
  api_key: "tvly-your-api-key-here"  # 替换为真实API Key
  search_depth: "advanced"
  max_results: 10
  max_search_rounds: 5
```

### 2. 代码调用示例

```python
from scenarios.scenario1_new_product_proposal.service import NewProductProposalService

# 初始化服务
service = NewProductProposalService()

# 方法1: 仅提取Excel
result = await service.extract_from_files(["产品信息.xlsx"])
print(result["products"])

# 方法2: 生成完整报告（使用Deep Research）
report = await service.generate_report(
    file_paths=["产品信息.xlsx"],
    use_deep_research=True  # 使用Deep Research
)

print(report["project_info"])      # 项目信息
print(report["five_views"])        # 五看分析
print(report["stp_info"])          # STP分析
print(report["four_p"])            # 4P分析

# 方法3: 生成报告（使用Mock数据）
report = await service.generate_report(
    file_paths=["产品信息.xlsx"],
    use_deep_research=False  # 使用Mock数据（快速）
)
```

### 3. 运行测试

```bash
cd backend
source venv/bin/activate

# 运行完整测试
python scenarios/scenario1_new_product_proposal/test_scenario1.py

# 测试Excel提取
python -c "import asyncio; from scenarios.scenario1_new_product_proposal.test_scenario1 import test_excel_extraction; asyncio.run(test_excel_extraction())"

# 测试Deep Research（需要配置Tavily API Key）
python -c "import asyncio; from scenarios.scenario1_new_product_proposal.test_scenario1 import test_deep_research; asyncio.run(test_deep_research())"
```

---

## 📊 测试结果

### Excel提取测试
```
✓ 成功提取 2 个产品
  - 蔓越莓曲奇饼干: LYF-BG-2026001
  - 蔓越莓曲奇饼干（礼盒装）: LYF-BG-2026001-LH

提取日志：
{
  'total_files': 1,
  'success_files': 1,
  'total_products': 2,
  'method_used': 'rule_based'
}
```

### 报告生成测试
```
✓ 报告生成成功！
  项目信息: 2 个产品
  五看分析: ['industry', 'customer', 'competition', 'self', 'opportunity']
  STP分析: ['segmentation', 'target_market', 'positioning', 'application_scenario', 'target_users']
  4P分析: ['product', 'price', 'place']
```

---

## 🎯 Deep Research使用的维度

以下维度会使用Deep Research Agent进行网页搜索和分析：

1. **看行业** - 行业背景、市场规模、品类现状、发展趋势
2. **看客户** - 目标人群、消费行为、需求洞察、痛点分析
3. **看竞争** - 竞争格局、主要竞品、自身优势、竞争策略
4. **看自己** - 市场地位、资源配置、产品协同、能力匹配
5. **看机会** - 市场机会、增长预期、营销策略、渠道策略
6. **市场细分** - 细分维度、细分市场、市场评估
7. **定位** - 核心定位、差异化价值、价格定位、品牌调性
8. **应用场景** - 核心场景、场景占比、场景特征、解决方案
9. **目标用户** - 人口特征、地理特征、行为特征、心理特征

其他维度（目标市场、4P）通过上下文推导生成。

---

## ⚙️ 配置说明

### Tavily API配置
```yaml
tavily:
  api_key: "your-api-key"      # 必需
  search_depth: "advanced"     # basic/advanced
  max_results: 10              # 每个查询返回结果数
  max_search_rounds: 5         # 最大迭代轮次
  timeout: 30                  # 超时时间（秒）
```

### Deep Research配置
```yaml
deep_research:
  max_iterations: 5            # 最大迭代轮次
  min_completeness_score: 0.75 # 最小完整度分数
  enable_cache: true           # 启用缓存
  cache_ttl: 3600              # 缓存时间（秒）
```

---

## 💰 成本估算

### 单次完整报告
- **Tavily API**: 约$0.5-1（50-100次搜索）
- **GPT-4 API**: 约$1-2（Planner/Evaluator/Synthesizer）
- **总成本**: 约$1.5-3/报告

### 优化建议
1. 使用缓存机制（减少重复搜索）
2. 调整max_iterations（减少迭代次数）
3. 使用GPT-3.5处理中间步骤（降低成本）

---

## 🐛 故障排查

### 1. Tavily API调用失败
- 检查API Key是否正确配置
- 检查网络连接
- 查看是否超过API调用限制

### 2. Excel提取失败
- 检查Excel文件格式（.xlsx/.xls）
- 检查表头是否存在
- 查看日志中的错误信息

### 3. Deep Research超时
- 增加`tavily.timeout`配置
- 减少`max_search_rounds`
- 减少`max_results`

---

## 📝 TODO

- [ ] AI辅助Excel提取（当规则匹配失败时）
- [ ] 搜索结果质量评分优化
- [ ] 支持更多文件格式（PDF、Word）
- [ ] 多语言支持
- [ ] 报告模板自定义
- [ ] 历史记录和缓存管理

---

## 🎉 完成状态

✅ Excel提取模块（100%）
✅ Deep Research Agent核心（100%）
✅ 服务层整合（100%）
✅ 测试脚本（100%）
✅ 文档说明（100%）

**系统已可投入使用！**

