# APIPost测试Scenario4接口指南

## 测试环境

- 后端地址: `http://localhost:8000`
- 前端地址: `http://localhost:5173`

## 完整测试流程

### 步骤1：上传产品白底图

#### 接口信息
- **URL**: `http://localhost:8000/api/scenario4/upload`
- **方法**: `POST`
- **Content-Type**: `multipart/form-data`

#### APIPost操作步骤

1. 新建请求
2. 选择方法: `POST`
3. 输入URL: `http://localhost:8000/api/scenario4/upload`
4. 点击 `Body` 标签
5. 选择 `form-data` 类型
6. 添加字段:
   - **Key**: `file` (注意是单数)
   - **Type**: 选择 `File`
   - **Value**: 点击选择一张产品图片（如：product.jpg）

#### 点击【发送】

#### 预期响应
```json
{
  "success": true,
  "message": "文件上传成功",
  "data": {
    "files": [
      {
        "file_id": "73cfaa24-b5d1-4e61-b5ad-5dafaaa6fc93",
        "filename": "product.jpg",
        "size": 123456
      }
    ]
  }
}
```

#### ⚠️ 重要
**复制并保存 `file_id`**，例如：`73cfaa24-b5d1-4e61-b5ad-5dafaaa6fc93`

---

### 步骤2：上传包装白底图

#### 操作（与步骤1相同）

1. **保持相同的URL和设置**
2. 选择不同的图片（如：package.jpg）
3. 点击【发送】

#### 预期响应
```json
{
  "success": true,
  "message": "文件上传成功",
  "data": {
    "files": [
      {
        "file_id": "4d010ba5-2e80-4709-b875-3e10277fea48",
        "filename": "package.jpg",
        "size": 234567
      }
    ]
  }
}
```

#### ⚠️ 重要
**复制并保存第二个 `file_id`**，例如：`4d010ba5-2e80-4709-b875-3e10277fea48`

---

### 步骤3：生成6张商品图片

#### 接口信息
- **URL**: `http://localhost:8000/api/scenario4/generate`
- **方法**: `POST`
- **Content-Type**: `application/json`

#### APIPost操作步骤

1. 新建请求
2. 选择方法: `POST`
3. 输入URL: `http://localhost:8000/api/scenario4/generate`
4. 点击 `Body` 标签
5. 选择 `raw` 类型
6. 在右侧下拉框选择 `JSON`
7. 输入以下JSON（**替换file_id为你在步骤1和2获取的实际ID**）:

```json
{
  "product_image_id": "73cfaa24-b5d1-4e61-b5ad-5dafaaa6fc93",
  "package_image_id": "4d010ba5-2e80-4709-b875-3e10277fea48",
  "product_features": "香辣牛肉干，选用优质黄牛后腿肉，传统工艺腌制48小时，香辣口味麻辣适中，高蛋白低脂肪，独立小包装便于携带，适合办公室零食和户外运动",
  "scenes": ["日常生活场景", "户外休闲场景"],
  "audiences": ["年轻潮流人群"]
}
```

#### 点击【发送】

⏰ **等待30-60秒**（图片生成需要时间）

#### 预期响应
```json
{
  "success": true,
  "message": "图片生成成功",
  "data": {
    "状态": "成功",
    "生成数量": 6,
    "images": [
      "a1b2c3d4-e5f6-7890-abcd-ef1234567890.png",
      "b2c3d4e5-f6g7-8901-bcde-f12345678901.png",
      "c3d4e5f6-g7h8-9012-cdef-123456789012.png",
      "d4e5f6g7-h8i9-0123-def1-234567890123.png",
      "e5f6g7h8-i9j0-1234-ef12-345678901234.png",
      "f6g7h8i9-j0k1-2345-f123-456789012345.png"
    ],
    "image_labels": [
      "Product Detail Image",
      "Product + Lifestyle Background",
      "Product Texture / Detail Close-up",
      "Raw Ingredient Image",
      "Ingredient Origin / Source Scene",
      "Ingredient Composition / Seasoning"
    ],
    "prompts": [
      "Professional product photography showing...",
      "Transform white background product...",
      "Extreme close-up focusing on...",
      "Fresh raw ingredients including...",
      "Natural pastoral scene showing...",
      "Minimalist composition featuring..."
    ]
  }
}
```

---

### 步骤4：查看生成的图片

#### 方法1：浏览器直接访问

从响应中复制第一张图片的文件名，例如 `a1b2c3d4-e5f6-7890-abcd-ef1234567890.png`

在浏览器中打开：
```
http://localhost:8000/static/scenario4/tmp/a1b2c3d4-e5f6-7890-abcd-ef1234567890.png
```

#### 方法2：APIPost中测试

1. 新建GET请求
2. 输入URL: `http://localhost:8000/static/scenario4/tmp/a1b2c3d4-e5f6-7890-abcd-ef1234567890.png`
3. 点击【发送】
4. 在响应区域会显示图片

#### 查看所有6张图片

依次访问：
1. `http://localhost:8000/static/scenario4/tmp/图片1文件名.png`
2. `http://localhost:8000/static/scenario4/tmp/图片2文件名.png`
3. `http://localhost:8000/static/scenario4/tmp/图片3文件名.png`
4. `http://localhost:8000/static/scenario4/tmp/图片4文件名.png`
5. `http://localhost:8000/static/scenario4/tmp/图片5文件名.png`
6. `http://localhost:8000/static/scenario4/tmp/图片6文件名.png`

---

## 请求参数详解

### product_features (必填)
产品特性描述，建议100-200字，包含：
- 产品名称
- 主要成分/原料
- 口味特点
- 工艺特点
- 营养价值
- 包装特点
- 适用场景

**示例**：
```
香辣牛肉干，选用优质黄牛后腿肉，传统工艺腌制48小时，
香辣口味麻辣适中，高蛋白低脂肪，独立小包装便于携带，
适合办公室零食和户外运动
```

### scenes (必填，数组)
场景类别，可多选：
- `"日常生活场景"` - 居家、日常零食、家庭聚会
- `"商务办公场景"` - 办公室零食、商务礼品
- `"户外休闲场景"` - 旅游、运动、户外活动

**示例**：
```json
["日常生活场景", "户外休闲场景"]
```

### audiences (必填，数组)
人群分类，可多选：
- `"年轻潮流人群"` - 18-30岁，追求时尚、品质
- `"家庭主力人群"` - 30-50岁，注重健康、实惠
- `"品质生活人群"` - 追求高品质、精致生活

**示例**：
```json
["年轻潮流人群"]
```

---

## 完整测试示例

### 示例1：香辣牛肉干

```json
{
  "product_image_id": "your-product-file-id",
  "package_image_id": "your-package-file-id",
  "product_features": "香辣牛肉干，选用优质黄牛后腿肉，传统工艺腌制48小时，香辣口味麻辣适中，高蛋白（每100g含35g蛋白质），低脂肪，独立小包装便于携带，适合办公室零食和户外运动",
  "scenes": ["日常生活场景", "户外休闲场景"],
  "audiences": ["年轻潮流人群"]
}
```

### 示例2：蜜汁猪肉脯

```json
{
  "product_image_id": "your-product-file-id",
  "package_image_id": "your-package-file-id",
  "product_features": "蜜汁猪肉脯，精选猪后腿肉，采用传统炭烤工艺，口感香甜软嫩入口即化，不添加防腐剂，真空包装保鲜，适合全家享用的健康零食",
  "scenes": ["日常生活场景", "商务办公场景"],
  "audiences": ["家庭主力人群"]
}
```

### 示例3：手撕鱿鱼丝

```json
{
  "product_image_id": "your-product-file-id",
  "package_image_id": "your-package-file-id",
  "product_features": "手撕鱿鱼丝，精选深海鱿鱼，低温慢烤保留鲜味，口感Q弹有嚼劲，低脂高蛋白，是追剧办公的最佳伴侣",
  "scenes": ["商务办公场景", "户外休闲场景"],
  "audiences": ["年轻潮流人群", "品质生活人群"]
}
```

---

## 错误处理

### 错误1：file_id不存在
```json
{
  "detail": "文件不存在: xxx-xxx-xxx"
}
```
**解决**: 检查file_id是否正确，重新上传图片

### 错误2：参数缺失
```json
{
  "detail": [
    {
      "loc": ["body", "product_features"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```
**解决**: 检查JSON格式，确保所有必填字段都存在

### 错误3：图片生成失败
```json
{
  "success": true,
  "data": {
    "images": [null, null, null, null, null, null]
  }
}
```
**解决**: 检查后端日志，可能是Gemini API配额不足或网络问题

---

## 验证清单

测试完成后，检查：

- [ ] 步骤1：产品图上传成功，获得file_id
- [ ] 步骤2：包装图上传成功，获得file_id  
- [ ] 步骤3：生成接口返回success: true
- [ ] 步骤3：返回6个图片文件名
- [ ] 步骤4：可以通过URL访问所有6张图片
- [ ] 图片1：产品+包装详情图
- [ ] 图片2：产品生活场景图
- [ ] 图片3：产品纹理特写
- [ ] 图片4：原材料图
- [ ] 图片5：原料产地场景
- [ ] 图片6：配料组成图

---

## 保存APIPost集合

建议在APIPost中创建一个"Scenario4图片生成"集合，包含3个请求：

1. **上传产品图** - POST `/api/scenario4/upload`
2. **上传包装图** - POST `/api/scenario4/upload`
3. **生成图片** - POST `/api/scenario4/generate`

这样可以快速重复测试。

---

## 常见问题

**Q: 生成时间太长？**
A: 正常情况下需要30-60秒，因为要生成6张图片

**Q: 如何下载生成的图片？**
A: 直接访问URL，浏览器会显示图片，右键保存即可

**Q: 图片保存在哪里？**
A: `backend/scenarios/scenario4_image_generation/tmp/` 目录

**Q: 可以重复使用同一个file_id吗？**
A: 可以，只要文件还在tmp目录中

**Q: 如何清理旧图片？**
A: 手动删除tmp目录中的.png文件，或实现自动清理脚本

---

**创建时间**: 2026-01-12
**测试工具**: APIPost / Postman
**后端版本**: FastAPI 0.x

