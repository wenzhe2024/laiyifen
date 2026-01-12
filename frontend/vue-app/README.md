# 来伊份Demo系统 - Vue 3 前端

## 项目简介

这是使用 Vue 3 + Vite 构建的来伊份Demo系统前端应用，采用模块化架构设计。

## 技术栈

- **Vue 3** - 渐进式JavaScript框架
- **Vue Router** - 官方路由管理器
- **Pinia** - 新一代状态管理库
- **Axios** - HTTP客户端
- **Vite** - 下一代前端构建工具

## 项目结构

```
vue-app/
├── public/              # 静态资源
├── src/
│   ├── api/            # API接口模块
│   │   ├── index.js    # Axios配置
│   │   └── scenario1.js # Scenario1 API
│   ├── assets/         # 资源文件
│   │   └── main.css    # 全局样式
│   ├── components/     # 公共组件
│   │   ├── AppHeader.vue
│   │   ├── AppSidebar.vue
│   │   ├── FileUpload.vue
│   │   ├── UploadProgress.vue
│   │   └── LoadingState.vue
│   ├── router/         # 路由配置
│   │   └── index.js
│   ├── stores/         # Pinia状态管理
│   │   └── scenario1.js
│   ├── views/          # 页面视图
│   │   ├── Scenario1View.vue
│   │   ├── Scenario2View.vue
│   │   └── ...
│   ├── App.vue         # 根组件
│   └── main.js         # 入口文件
├── index.html          # HTML模板
├── vite.config.js      # Vite配置
└── package.json        # 项目配置
```

## 模块说明

### API模块 (`src/api/`)

- **index.js**: Axios配置，包含请求/响应拦截器
- **scenario1.js**: Scenario1相关API（上传文件、分析产品、删除文件）

### 状态管理 (`src/stores/`)

使用Pinia进行状态管理，每个场景一个独立的store：

- **scenario1.js**: 
  - State: 文件列表、上传进度、分析结果等
  - Actions: 上传文件、分析产品、重置状态等

### 组件 (`src/components/`)

- **AppHeader.vue**: 顶部导航栏
- **AppSidebar.vue**: 侧边菜单栏
- **FileUpload.vue**: 文件上传组件（支持拖拽）
- **UploadProgress.vue**: 上传进度条组件
- **LoadingState.vue**: 加载状态组件

### 视图 (`src/views/`)

- **Scenario1View.vue**: 新品提案报告页面（完整实现）
- **Scenario2-8View.vue**: 其他场景占位页面

## 安装依赖

```bash
cd vue-app
npm install
```

## 开发运行

```bash
npm run dev
```

访问 http://localhost:3000

## 构建生产版本

```bash
npm run build
```

## 主要功能

### Scenario1 - 新品提案报告

1. **文件上传**
   - 支持点击和拖拽上传
   - 多文件上传
   - 实时上传进度显示
   - 文件列表管理

2. **产品分析**
   - 自动提取Excel产品信息
   - 调用GPT进行多维度市场分析
   - 实时分析状态反馈

3. **报告生成**
   - 自动填充基本信息（产品名称、编号、品类等）
   - 自动填充市场分析（看行业、看竞争、看客户等9个维度）
   - 支持手动编辑
   - 报告保存

## API代理配置

在 `vite.config.js` 中配置了API代理：

```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

所有 `/api/*` 请求会被代理到后端服务器 `http://localhost:8000`

## 与原前端的区别

### 原前端（public/）
- 原生HTML + JavaScript
- 文件耦合度高
- 难以维护和扩展

### Vue前端（vue-app/）
- ✅ 组件化架构
- ✅ 模块化设计
- ✅ 状态管理（Pinia）
- ✅ 路由管理（Vue Router）
- ✅ 响应式UI
- ✅ 易于维护和扩展
- ✅ 代码复用性高
- ✅ TypeScript支持（可选）

## 开发注意事项

1. **状态管理**: 使用Pinia store管理组件状态，避免props drilling
2. **API调用**: 统一通过 `src/api/` 模块调用后端接口
3. **组件复用**: 将通用UI组件抽取到 `src/components/`
4. **路由懒加载**: 视图组件使用动态导入，优化首屏加载
5. **样式作用域**: 组件样式使用 `scoped` 避免全局污染

## 后续扩展

其他场景（Scenario2-8）可以参考Scenario1的实现模式：

1. 创建对应的API模块 (`src/api/scenarioX.js`)
2. 创建Pinia store (`src/stores/scenarioX.js`)
3. 创建视图组件 (`src/views/ScenarioXView.vue`)
4. 复用公共组件（FileUpload、LoadingState等）

## 技术支持

如有问题，请联系开发团队。

