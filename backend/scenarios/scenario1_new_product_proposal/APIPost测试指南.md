# APIPost 测试指南 - Deep Research Agent

## 快速开始

### 1. 打开APIPost并创建请求

1. 打开APIPost应用
2. 点击"新建请求"
3. 选择请求方法：`POST`

### 2. 配置请求URL

```
http://localhost:8000/api/scenario1/deep-research
```

### 3. 配置请求头（Headers）

点击 Headers 标签页，添加以下两个请求头：

| Key | Value |
|-----|-------|
| Content-Type | application/json |
| accept | application/json |

### 4. 配置请求体（Body）

1. 点击 Body 标签页
2. 选择 **raw**
3. 选择格式为 **JSON**
4. 输入以下JSON数据：

```json
{
  "question": "来伊份零食品牌的市场定位是什么？"
}
```

### 5. 发送请求

1. 点击 **发送** 按钮
2. 等待响应（大约15-30秒）
3. 查看响应结果

---

## 测试用例

### 测试用例1: 品牌分析
```json
{
  "question": "来伊份零食品牌的市场定位是什么？"
}
```
**预期结果**: 获得关于来伊份品牌定位的详细研究报告

---

### 测试用例2: 行业趋势
```json
{
  "question": "2024年中国零食行业的发展趋势是什么？"
}
```
**预期结果**: 获得2024年零食行业趋势分析报告

---

### 测试用例3: 消费者研究
```json
{
  "question": "健康零食市场的消费者需求有哪些？"
}
```
**预期结果**: 获得消费者需求分析报告

---

### 测试用例4: 竞争分析
```json
{
  "question": "来伊份相比三只松鼠的竞争优势在哪里？"
}
```
**预期结果**: 获得竞争优势对比分析报告

---

### 测试用例5: 产品创新
```json
{
  "question": "零食行业最新的产品创新方向有哪些？"
}
```
**预期结果**: 获得产品创新方向研究报告

---

## 响应结果示例

### 成功响应（Status 200）

```json
{
  "success": true,
  "message": "研究完成，共收集 15 个信息源",
  "data": {
    "status": "success",
    "question": "来伊份零食品牌的市场定位是什么？",
    "report": "# 来伊份零食品牌市场定位研究报告\n\n## 执行摘要\n\n来伊份作为中国知名零食连锁品牌...",
    "sources_count": 15,
    "iterations": 2,
    "research_log": [...],
    "sources": [...]
  }
}
```

### 查看报告内容

响应成功后，在 `data.report` 字段中可以看到完整的Markdown格式研究报告。

---

## 响应字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| success | boolean | 是否成功 |
| message | string | 响应消息 |
| data.status | string | 研究状态 |
| data.question | string | 原始问题 |
| data.report | string | 研究报告（Markdown） |
| data.sources_count | number | 信息源数量 |
| data.iterations | number | 迭代次数 |
| data.research_log | array | 研究过程日志 |
| data.sources | array | 信息源列表 |

---

## 注意事项

### ⏱️ 响应时间
- **正常**: 15-30秒
- **较长**: 30-60秒（复杂问题）
- **超时**: >60秒（可能需要优化问题）

### ✅ 成功标志
- HTTP状态码: 200
- success: true
- data.status: "success"

### ❌ 失败处理
- 检查服务器是否运行: `curl http://localhost:8000/health`
- 检查请求格式是否正确
- 查看错误详情: `data.error` 或 `detail` 字段

---

## 高级测试

### 1. 查看研究过程

在响应中的 `data.research_log` 可以看到完整的研究过程：
- planning: 研究规划
- search_iteration_N: 第N次搜索
- analysis_iteration_N: 第N次分析

### 2. 查看信息源

在响应中的 `data.sources` 可以看到所有收集的信息源：
- title: 标题
- url: 来源URL
- content: 内容摘要
- score: 相关性评分

### 3. 查看迭代次数

`data.iterations` 显示了研究迭代了几次：
- 1次: 信息充分，一次搜索完成
- 2-3次: 需要多次搜索补充信息
- 3次: 达到最大迭代限制

---

## 故障排查

### 问题1: 连接失败
**症状**: Connection refused  
**解决**: 
```bash
# 检查后端服务
curl http://localhost:8000/health

# 如果失败，启动后端
cd backend && python run.py
```

### 问题2: 请求超时
**症状**: Timeout after 60 seconds  
**解决**: 
- 简化问题描述
- 增加超时时间设置
- 检查网络连接

### 问题3: 500错误
**症状**: Internal Server Error  
**解决**: 
- 查看后端日志
- 检查API配置（OpenAI/Tavily）
- 查看响应中的 detail 字段

---

## 保存和导出

### 保存请求
1. 测试成功后，点击 APIPost 的"保存"按钮
2. 命名为"Deep Research Agent"
3. 选择项目文件夹

### 导出结果
1. 响应结果可以导出为JSON
2. 报告内容（`data.report`）可复制为Markdown文件
3. 使用Markdown阅读器查看格式化报告

---

## 性能测试

建议测试以下场景：

1. **简单问题**: 1-2个关键词
2. **复杂问题**: 多维度分析需求
3. **中英文混合**: 测试多语言支持
4. **连续请求**: 测试并发性能

---

## 成功标准

测试通过标准：
- ✅ HTTP状态码 200
- ✅ success 字段为 true
- ✅ 报告内容完整（>500字）
- ✅ 信息源 >= 5个
- ✅ 响应时间 < 60秒

---

**测试准备完成！现在可以开始在APIPost中测试了。** 🚀

