# Scenario3 商品规格书编写 - 开发完成

## 📋 功能概述

已完成scenario3的开发，实现了商品规则书编写应用。用户可以上传若干个商品相关文件，系统会自动提取内容并填充到产品信息登记表Excel模板中。

## 🎯 主要功能

1. **文件上传** - 用户可上传多个PDF、Excel等格式的商品相关文件
2. **自动提取** - 系统自动读取文件内容并解析产品配料表和工艺流程信息
3. **Excel生成** - 基于模板生成填充好的产品信息登记表
4. **文件下载** - 用户可下载生成的Excel文件

## 🔧 技术实现

### 后端实现

#### 1. Service层 (`backend/scenarios/scenario3_product_spec/service.py`)

- **FileStorage类**: 管理文件的上传、存储和检索
- **ProductSpecService类**: 核心业务逻辑
  - `save_uploaded_file()`: 保存上传的文件到tmp目录
  - `generate_excel()`: 调用extract_and_fill.py生成Excel
  - `get_excel_path()`: 获取生成的Excel文件路径

#### 2. API接口 (`backend/main.py`)

新增的API端点：

```python
# 上传文件
POST /api/scenario3/v2/upload
参数: files (multipart/form-data)
返回: { "files": [{ "file_id", "filename", "size" }] }

# 生成Excel
POST /api/scenario3/v2/generate
参数: { "file_ids": ["uuid1", "uuid2", ...] }
返回: { "file_id": "excel_uuid", "filename": "...", "status": "success" }

# 下载Excel
GET /api/scenario3/v2/download/{file_id}
返回: Excel文件下载
```

#### 3. 核心处理逻辑 (`extract_and_fill.py`)

- 使用AI语义解析器（支持OpenAI GPT）
- 智能提取原材料信息（名称、类型、投入量、产地、品牌等）
- 解析工艺流程信息
- 填充到Excel模板中

### 前端实现

#### 1. vue-app-new版本 (`frontend/vue-app-new/src/views/Scenario3.vue`)

简洁版界面，适合快速开发和测试。

#### 2. vue-app版本 (`frontend/vue-app/src/views/Scenario3View.vue`)

完整版界面，包含：
- 拖拽上传支持
- 实时上传进度显示
- 文件列表管理
- 生成状态展示
- 成功/失败提示

## 📂 文件结构

```
backend/scenarios/scenario3_product_spec/
├── service.py                          # 服务层（新）
├── extract_and_fill.py                 # 核心处理逻辑
├── 新品引进产品信息登记表.xls         # Excel模板
├── tmp/                                # 临时文件存储目录（新）
│   ├── [uploaded-files]               # 用户上传的文件
│   └── [generated-excel]              # 生成的Excel文件
├── mock_data.py                        # Mock数据
└── prompts.txt                         # AI提示词

frontend/vue-app-new/src/views/
└── Scenario3.vue                       # 前端页面（简洁版）

frontend/vue-app/src/views/
└── Scenario3View.vue                   # 前端页面（完整版）
```

## 🚀 使用流程

### 1. 启动服务

**后端**:
```bash
cd backend
source venv/bin/activate
python run.py
```

**前端**:
```bash
cd frontend/vue-app-new
npm run dev
```

### 2. 访问页面

打开浏览器访问: `http://localhost:5173/scenario3`

### 3. 操作步骤

1. **上传文件** 
   - 点击上传区域或拖拽文件
   - 支持多个文件同时上传
   - 文件会立即上传到后端tmp目录

2. **生成Excel**
   - 确认文件上传完成
   - 点击"生成产品信息登记表"按钮
   - 等待系统处理（可能需要几秒到几十秒）

3. **下载结果**
   - 生成成功后会显示成功提示
   - 点击"下载产品信息登记表"按钮
   - Excel文件会自动下载到本地

## 🎨 页面样式

页面样式与scenario1和scenario2保持一致：
- 统一的来伊份品牌色（#e60000）
- 渐变按钮效果
- 流畅的动画过渡
- 响应式布局设计
- 友好的加载和成功提示

## ⚙️ 配置要求

### 环境变量

如果需要使用AI智能解析功能，需要配置OpenAI API Key:

在 `backend/.env` 文件中添加:
```
OPENAI_API_KEY=your_api_key_here
```

如果未配置，系统会使用规则解析作为备选方案。

### 依赖包

确保已安装以下Python包：
```
xlrd
xlwt
xlutils
pdfplumber
pandas
openai
python-dotenv
```

## 🔍 核心功能说明

### 文件解析

系统支持解析以下格式的文件：
- **PDF**: 使用pdfplumber提取表格和文本
- **Excel**: 使用pandas读取工作表数据

### 信息提取

使用AI语义理解，可以识别：
- **产品配料表**: 原材料名称、类型、投入量、产地、品牌、规格
- **工艺流程**: 工艺步骤、关键控制点、控制参数

### 数据验证

系统会对提取的数据进行验证：
- 配料名称有效性检查
- 投入量范围检查
- 重复数据去除
- 无效数据过滤

### Excel填充

填充到模板的字段：
- **产品配料表**（第17-27行）
  - 配料名称（第D列）
  - 配方占比（第E列）
  - 供应商信息（第G列）

- **工艺流程信息**（第33-44行）
  - 主要工艺流程步骤（第C列）
  - 是否关键控制点（第F列）
  - 关键控制点限值描述（第G列）

## 📝 注意事项

1. **文件格式**: 确保上传的文件是有效的PDF或Excel格式
2. **文件内容**: 文件应包含产品配料表或工艺流程相关信息
3. **AI解析**: 首次使用可能需要较长时间，建议配置OpenAI API以获得更好效果
4. **文件清理**: tmp目录中的文件会保留，建议定期清理旧文件

## 🐛 常见问题

### Q: 生成失败怎么办？
A: 检查：
1. 上传的文件是否有效
2. 文件内容是否包含所需信息
3. 后端日志中的错误信息

### Q: 下载按钮不可点击？
A: 确保：
1. Excel已成功生成（查看页面提示）
2. 浏览器允许文件下载

### Q: 提取的信息不准确？
A: 建议：
1. 配置OpenAI API Key使用AI解析
2. 确保上传的文件格式清晰、信息完整
3. 检查文件中表格的格式是否规范

## ✅ 测试清单

- [x] 文件上传功能
- [x] 多文件同时上传
- [x] 上传进度显示
- [x] Excel生成功能
- [x] Excel下载功能
- [x] 错误处理和提示
- [x] 页面样式统一性
- [x] 响应式布局

## 🎉 完成状态

scenario3的前后端开发已全部完成，可以正常使用！

