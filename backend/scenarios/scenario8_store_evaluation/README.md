# Scenario8: AI门店评价

## 功能简介

AI综合多维度数据（如门店巡检记录、盈亏、店铺评分、租金、运营、财务、位置等），构建评估模型，自动对门店进行分级评价与健康度诊断，输出经营建议。

## 数据说明

### 评分维度

系统从6个维度评估门店表现：

1. **巡检记录** (20%权重) - 门店日常巡检得分，反映规范性
2. **盈利状况** (25%权重) - 门店盈利能力，最重要的指标
3. **店铺评分** (15%权重) - 顾客评价和满意度
4. **租金成本** (15%权重) - 租金成本控制情况
5. **运营效率** (15%权重) - 日常运营效率指标
6. **位置优势** (10%权重) - 地理位置和客流量优势

### 门店等级

- **A级** (85分以上) - 优秀门店，各项指标均衡发展
- **B级** (70-84分) - 良好门店，仍有提升空间
- **C级** (70分以下) - 需要重点关注和改进

## 目录结构

```
scenario8_store_evaluation/
├── service.py                    # 门店评价服务
├── generate_store_data.py        # 生成门店评分数据脚本
├── store_evaluation_data.xlsx    # 门店评分数据Excel
├── beijing_stores.json           # 北京门店基础信息
├── prompts.txt                   # AI提示词模板
├── mock_data.py                  # Mock数据
├── test_service.py               # 服务测试脚本
└── README.md                     # 本文档
```

## 使用步骤

### 1. 生成门店评分数据

```bash
cd /Users/wenzheli/来伊份/laiyifen-system/backend/scenarios/scenario8_store_evaluation
python generate_store_data.py
```

这将：
- 从 `beijing_stores.json` 读取44家北京门店信息
- 为每家门店生成6个维度的评分数据
- 计算综合得分和门店等级
- 生成 `store_evaluation_data.xlsx` 文件

### 2. 测试服务

```bash
cd /Users/wenzheli/来伊份/laiyifen-system/backend
source venv/bin/activate
PYTHONPATH=/Users/wenzheli/来伊份/laiyifen-system/backend:$PYTHONPATH python scenarios/scenario8_store_evaluation/test_service.py
```

### 3. 启动后端服务

```bash
cd /Users/wenzheli/来伊份/laiyifen-system/backend
source venv/bin/activate
python run.py
```

**注意**: 如果后端已经在运行，需要重启才能加载新的scenario8路由。

### 4. 访问前端页面

前端服务启动后，访问对应的scenario8页面即可看到：
- 统计概览卡片（总门店数、各等级门店数、平均得分）
- 门店列表（卡片式展示，可按等级筛选、搜索）
- 门店详情弹窗（点击门店卡片）
  - 基本信息
  - 雷达图可视化
  - 各维度详细评分
  - AI经营建议

## API接口

### 1. 获取门店列表

```http
GET /api/scenario8/stores
```

返回所有门店的概览信息，包含基本信息和评分。

### 2. 获取门店详情

```http
GET /api/scenario8/store/{store_id}
```

返回指定门店的详细信息（不包含AI建议）。

### 3. 生成门店评价

```http
POST /api/scenario8/evaluate/{store_id}?use_mock={true|false}
```

为指定门店生成AI评价和经营建议。
- `use_mock=true`: 使用规则生成建议（快速）
- `use_mock=false`: 使用AI生成建议（需要调用AI服务）

### 4. 获取统计信息

```http
GET /api/scenario8/statistics
```

返回整体统计数据。

## 数据文件格式

### store_evaluation_data.xlsx

Excel文件包含以下列：

| 列名 | 说明 |
|------|------|
| 门店名称 | 门店完整名称 |
| 门店位置 | 门店地址 |
| 巡检记录得分 | 0-100分 |
| 盈利状况得分 | 0-100分 |
| 店铺评分得分 | 0-100分 |
| 租金成本得分 | 0-100分 |
| 运营效率得分 | 0-100分 |
| 位置优势得分 | 0-100分 |
| 综合得分 | 加权平均分 |
| 门店等级 | A/B/C |

Excel文件包含：
- 标题行样式（红色背景，白色文字）
- 根据等级着色（A级绿色，B级黄色，C级红色）
- 冻结首行
- 适当的列宽

## 前端功能特性

1. **响应式设计** - 支持桌面和移动设备
2. **实时筛选** - 按等级筛选、关键词搜索
3. **可视化展示** - 雷达图、进度条、评分圈
4. **渐进式加载** - 先显示列表，点击后加载详情
5. **双模式生成** - 支持AI生成和快速Mock生成
6. **现代UI** - 卡片式布局，悬停效果，模态框

## AI建议生成

系统支持两种建议生成方式：

### 1. Mock模式（快速）

基于规则生成建议，根据综合得分提供标准化的评价和建议：
- A级门店：强调优势保持，提供发展建议
- B级门店：分析改进空间，提供提升方案
- C级门店：警示风险，提供紧急改进措施

### 2. AI模式（智能）

调用AI服务，基于提示词模板生成个性化建议：
- 整体表现评价
- 优势分析（突出高分维度）
- 问题分析（关注低分维度）
- 具体改进建议（3-5条可执行建议）
- 风险提示

## 注意事项

1. Excel文件需要openpyxl库支持
2. 前端雷达图使用Chart.js
3. AI模式需要配置AI服务（config.py）
4. 后端修改后需重启服务器
5. 门店数据来自高德地图API

## 技术栈

### 后端
- FastAPI
- openpyxl (Excel处理)
- OpenAI API (AI建议生成)

### 前端
- Vue 3 (Composition API)
- Chart.js (雷达图)
- Axios (HTTP请求)
- 原生CSS (样式)

## 开发计划

- [x] 生成门店评分数据脚本
- [x] 后端服务实现
- [x] API路由配置
- [x] 前端页面开发
- [x] 雷达图可视化
- [x] AI建议生成
- [ ] 数据导出功能
- [ ] 历史记录对比
- [ ] 门店排名趋势图

