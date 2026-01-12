# Scenario6 - AI巡店规划助手

## 功能概述

AI巡店规划助手帮助用户智能规划门店巡访路线，支持两种模式：
1. **筛选+定时间模式**：通过选择营收规模、门店等级、装修风格等条件筛选门店，然后设定时间参数生成巡店计划
2. **自然语言模式**：用户直接用自然语言描述需求，系统通过Text2SQL技术自动查询并生成巡店计划

## 数据准备

### 门店数据库
- **位置**: `backend/scenarios/scenario6_store_tour/stores.db`
- **数据来源**: `beijing_stores.json` (44家北京门店)
- **表结构**:
  - `id`: 门店ID
  - `name`: 门店名称
  - `adname`: 行政区（如"朝阳区"、"西城区"）
  - `business_area`: 商圈
  - `address`: 详细地址
  - `location`: 经纬度坐标
  - `store_level`: 门店等级（A/B/C/D）
  - `revenue`: 年营收（万元）
  - `decoration_style`: 装修风格（现代简约/传统中式/温馨家居/时尚潮流）

### Mock数据分布
- **总门店数**: 44家
- **等级分布**: A级(13), B级(14), C级(6), D级(11)
- **装修风格**: 传统中式(17), 时尚潮流(9), 温馨家居(8), 现代简约(10)
- **营收范围**: 
  - A级: 2000-5000万
  - B级: 1000-2000万
  - C级: 500-1000万
  - D级: 100-500万

## 后端API

### 1. 获取所有门店列表
**接口**: `GET /api/scenario6/stores`

**响应示例**:
```json
{
  "success": true,
  "message": "获取到 44 家门店",
  "data": {
    "stores": [
      {
        "id": 1,
        "name": "来伊份(西单北大街店)",
        "adname": "西城区",
        "business_area": "西单",
        "address": "...",
        "location": "116.xxx,39.xxx",
        "store_level": "B",
        "revenue": 1931.84,
        "decoration_style": "现代简约"
      }
    ]
  }
}
```

### 2. 筛选门店
**接口**: `POST /api/scenario6/filter-stores`

**请求参数**:
```json
{
  "revenue_range": "<500",  // 可选: "<500", "500-1000", "1000-2000", ">2000"
  "store_level": "D",       // 可选: "A", "B", "C", "D"
  "decoration_style": "现代简约"  // 可选: 装修风格
}
```

### 3. 基于筛选生成巡店计划
**接口**: `POST /api/scenario6/generate-plan-by-filter`

**请求参数**:
```json
{
  "store_ids": [1, 2, 3],
  "start_time": "2026-01-13 13:00",
  "total_duration": 180,
  "duration_per_store": 30,
  "start_location": "xxx门店"  // 可选
}
```

**响应示例**:
```json
{
  "success": true,
  "message": "巡店计划生成成功",
  "data": {
    "plan": "## 巡店总览\n...",
    "route_points": [
      {
        "name": "来伊份(西单北大街店)",
        "lng": 116.xxx,
        "lat": 39.xxx,
        "address": "..."
      }
    ],
    "stores": [...]
  }
}
```

### 4. 基于自然语言生成巡店计划（Text2SQL）
**接口**: `POST /api/scenario6/generate-plan-by-nl`

**请求参数**:
```json
{
  "query": "今天下午1点，巡店朝阳区的门店，门店等级为D类，且年营收规模小于1000万的",
  "start_time": "2026-01-13 13:00",
  "total_duration": 120,
  "duration_per_store": 30
}
```

**响应示例**:
```json
{
  "success": true,
  "message": "巡店计划生成成功",
  "data": {
    "sql": "SELECT ... WHERE adname='朝阳区' AND store_level='D' AND revenue<1000",
    "plan": "## 巡店总览\n...",
    "route_points": [...],
    "stores": [...]
  }
}
```

## 前端页面

### 页面结构
- **文件位置**: `frontend/vue-app-new/src/views/Scenario6.vue`
- **路由**: `/scenario6`

### 功能模块

#### 1. 门店列表展示
- 下拉列表显示所有门店
- 显示门店名称、地区、等级、营收等信息
- 选择门店后显示详细信息

#### 2. 模式选择
- 筛选+定时间模式
- 自然语言查询模式

#### 3. 筛选+定时间模式
- **筛选条件**:
  - 营收规模（4个选项）
  - 门店等级（A/B/C/D）
  - 装修风格（4种）
- **时间设置**:
  - 开始时间（datetime-local）
  - 总时长（分钟）
  - 每店停留时长（分钟）
  - 起始位置（可选）
- **筛选结果**: 显示符合条件的门店列表，支持多选

#### 4. 自然语言模式
- **输入框**: 描述巡店需求的文本框
- **时间设置**: 与筛选模式相同
- **示例**: "今天下午1点，从xxx门店出发，巡店朝阳区的门店，下午我只有2个小时时间，我要去看门店等级为D类，且年营收规模小于1000万的"

#### 5. 巡店计划展示
- **文本展示**: 详细的巡店计划（markdown格式）
- **高德地图**: 
  - 显示所有门店位置标记
  - 绘制巡店路线
  - 自动适配视野

## 核心技术

### Text2SQL实现
- **模型**: GPT-5.2
- **实现位置**: `backend/scenarios/scenario6_store_tour/service.py::text_to_sql()`
- **原理**: 
  1. 构建包含数据库表结构的system prompt
  2. 将用户自然语言查询发送给GPT
  3. GPT返回SQL查询语句
  4. 执行SQL获取门店列表
  5. 调用GPT生成巡店计划

### 巡店计划生成
- **模型**: GPT-5.2
- **考虑因素**:
  - 门店地理位置（减少往返）
  - 时间限制（总时长、单店停留时长）
  - 优先级（D级和营收低的门店优先）
  - 交通时间估算
- **输出格式**:
  - 巡店总览
  - 详细时间表
  - 路线说明
  - 预计总时长

### 地图集成
- **地图服务**: 高德地图 Web API
- **功能**:
  - 标记门店位置
  - 绘制路线
  - 自动缩放适配
- **API Key**: 测试用key（生产环境需替换）

## 测试

### 运行测试脚本
```bash
cd backend/scenarios/scenario6_store_tour
python test_api.py
```

### 测试内容
1. 获取所有门店
2. 筛选门店（D级，营收<500万）
3. 基于筛选生成巡店计划
4. 基于自然语言生成巡店计划

### 测试结果
- ✅ 所有API接口正常工作
- ✅ Text2SQL成功将自然语言转换为SQL
- ✅ GPT生成详细的巡店计划
- ✅ 支持地理位置优化和时间规划

## 部署说明

### 创建数据库
```bash
cd backend/scenarios/scenario6_store_tour
python create_database.py
```

### 启动服务
```bash
# 后端
cd backend
source venv/bin/activate
python run.py

# 前端
cd frontend/vue-app-new
npm run dev
```

### 访问页面
- 前端: http://localhost:5173/scenario6
- API文档: http://localhost:8000/docs

## 注意事项

1. **数据库文件**: `stores.db` 需要先通过 `create_database.py` 创建
2. **API Key**: 系统会从 `config.yaml` 读取GPT API key
3. **地图Key**: 前端使用的高德地图key是测试用的，生产环境需要替换
4. **Text2SQL准确性**: 依赖GPT-5.2的理解能力，复杂查询可能需要调整prompt
5. **交通时间**: 目前由GPT估算，可以考虑集成实际的路线规划API提高准确性

## 未来改进方向

1. **实时路况**: 集成高德路线规划API获取实时交通时间
2. **多日巡店**: 支持跨天的巡店计划
3. **导出功能**: 导出巡店计划为PDF或Excel
4. **历史记录**: 保存历史巡店计划
5. **门店标签**: 支持更多筛选维度（如是否需要整改、上次巡店时间等）

