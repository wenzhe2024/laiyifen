# 来伊份智能招标系统

## 项目简介

这是一个为来伊份公司开发的智能招标系统Demo，展示8个AI应用场景的能力。

## 技术栈

- **后端**: Python 3.8+ / FastAPI
- **前端**: Vue 3 / Element Plus
- **AI服务**: GPT-4 / 豆包 / Nano Banana Pro

## 功能模块

1. ✅ 新品提案报告编写
2. ✅ 商品卖点生成
3. ✅ 商品规格书编写
4. ✅ 商品图片制作
5. ✅ 商品图片审核
6. ✅ AI巡店计划
7. ✅ AI返图审核
8. ✅ AI门店评价

## 快速开始

### 前置要求

- Python 3.8+
- Node.js 16+
- pip
- npm

### 方法一：使用启动脚本（推荐）

```bash
cd laiyifen-system
chmod +x start.sh
./start.sh
```

### 方法二：手动启动

#### 1. 启动后端

```bash
cd backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\\Scripts\\activate

# 安装依赖
pip install -r requirements.txt

# 启动服务
python main.py
```

后端将在 http://localhost:8000 启动

#### 2. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端将在 http://localhost:3000 启动

## 配置AI服务

编辑 `backend/config/config.yaml`，填入您的API密钥：

```yaml
ai_services:
  gpt:
    api_key: "your-gpt-api-key-here"
  doubao:
    api_key: "your-doubao-api-key-here"
  nano_banana:
    api_key: "your-nano-banana-api-key-here"
```

### 测试AI服务

```bash
cd backend
source venv/bin/activate
python api_test.py
```

## Demo模式

所有API接口都支持 `use_mock=true` 参数，使用预置的Mock数据快速演示，无需配置真实的AI服务。

示例：
```bash
curl -X POST "http://localhost:8000/api/scenario1/generate-report?use_mock=true" \\
  -F "files=@test.pdf"
```

## API文档

- 在线文档：http://localhost:8000/docs
- Markdown文档：[API文档.md](./API文档.md)

## 项目结构

```
laiyifen-system/
├── backend/                  # 后端项目
│   ├── config/              # 配置文件
│   │   ├── config.yaml      # 主配置
│   │   └── __init__.py      # 配置加载器
│   ├── services/            # AI服务封装
│   │   ├── ai_base.py       # 基类
│   │   ├── gpt_service.py   # GPT服务
│   │   ├── doubao_service.py # 豆包服务
│   │   ├── nano_banana_service.py # Nano Banana服务
│   │   └── __init__.py      # 服务管理器
│   ├── scenarios/           # 8个应用场景
│   │   ├── scenario1_new_product_proposal/
│   │   │   ├── service.py   # 业务逻辑
│   │   │   └── mock_data.py # Mock数据
│   │   ├── scenario2_selling_points/
│   │   ├── scenario3_product_spec/
│   │   ├── scenario4_image_generation/
│   │   ├── scenario5_image_audit/
│   │   ├── scenario6_store_tour/
│   │   ├── scenario7_store_photo_audit/
│   │   └── scenario8_store_evaluation/
│   ├── main.py              # FastAPI主应用
│   ├── api_test.py          # API测试脚本
│   └── requirements.txt     # Python依赖
├── frontend/                # 前端项目
│   ├── src/
│   │   ├── components/      # Vue组件
│   │   ├── views/           # 页面视图
│   │   ├── api/             # API调用
│   │   ├── router/          # 路由配置
│   │   ├── App.vue          # 根组件
│   │   └── main.js          # 入口文件
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── API文档.md               # API接口文档
├── README.md                # 项目说明
└── start.sh                 # 启动脚本
```

## 开发说明

### 后端开发

每个场景都是独立的模块，位于 `backend/scenarios/` 目录下：

- `service.py`: 业务逻辑和AI调用
- `mock_data.py`: Mock数据，用于快速Demo

添加新场景：
1. 在 `scenarios/` 下创建新文件夹
2. 实现 `service.py` 中的业务逻辑
3. 在 `main.py` 中添加路由
4. 提供Mock数据供演示使用

### 前端开发

基于Vue 3 + Element Plus开发，使用Vite作为构建工具。

### AI服务切换

系统支持多个AI服务，可以通过配置自动切换。如果主服务不可用，会自动使用备用服务。

## 注意事项

1. 这是Demo项目，重点展示AI能力，未实现完整的生产级功能
2. 文件上传目前存储在本地，生产环境建议使用云存储
3. 任务状态使用内存存储，重启后会丢失，生产环境建议使用Redis
4. AI服务调用会产生费用，建议开发时使用Mock模式

## License

MIT

## 联系方式

如有问题，请联系开发团队。

