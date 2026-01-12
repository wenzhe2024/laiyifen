# Scenario 4: 商品图片生成

## 功能概述

基于用户上传的产品白底图和包装白底图，结合产品特性描述、场景类别和人群分类，生成6张不同类型的商品图片。

## 生成的图片类型

1. **Product Detail Image** - 产品详情图（产品+包装）
2. **Product + Lifestyle Background Image** - 产品+生活场景背景图
3. **Product Texture / Detail Close-up** - 产品纹理/细节特写
4. **Raw Ingredient Image** - 原材料图片
5. **Ingredient Origin / Source Scene** - 原料产地/来源场景
6. **Ingredient Composition / Seasoning Image** - 原料组成/调味料图片

## 工作流程

### 1. 用户输入

- **产品白底图**: 产品的白底照片
- **包装白底图**: 包装的白底照片
- **产品特性**: 文字描述（如成分、口味、特点等）
- **场景类别**: 
  - 日常生活场景
  - 商务办公场景
  - 户外休闲场景
- **人群分类**:
  - 年轻潮流人群
  - 家庭主力人群
  - 品质生活人群

### 2. Meta Prompt生成

系统使用GPT-4基于用户输入生成6个专业的图片生成prompts。每个prompt都针对特定的图片类型优化。

### 3. 图片生成

- **Prompt 1**: 使用产品图+包装图作为参考
- **Prompt 2**: 使用产品图作为参考
- **Prompt 3**: 使用产品图作为参考
- **Prompt 4-6**: 不使用参考图片，纯基于文本描述生成

## API端点

### 上传图片

```bash
POST /api/scenario4/upload
Content-Type: multipart/form-data

Parameters:
- file: 图片文件
- type: "product" 或 "package"

Response:
{
  "success": true,
  "message": "文件上传成功",
  "data": {
    "file_id": "uuid",
    "filename": "image.jpg",
    "type": "product",
    "size": 12345
  }
}
```

### 生成图片

```bash
POST /api/scenario4/generate
Content-Type: application/json

Body:
{
  "product_image_id": "uuid1",
  "package_image_id": "uuid2",
  "product_features": "香辣牛肉干，选用优质牛肉...",
  "scenes": ["日常生活场景", "户外休闲场景"],
  "audiences": ["年轻潮流人群"]
}

Response:
{
  "success": true,
  "message": "图片生成成功",
  "data": {
    "状态": "成功",
    "生成数量": 6,
    "images": [
      "data:image/png;base64,...",
      "data:image/png;base64,...",
      ...
    ],
    "image_labels": [
      "Product Detail Image",
      ...
    ],
    "prompts": [
      "Professional product photography...",
      ...
    ]
  }
}
```

## 当前实现状态

### ✅ 已完成

- 前端页面（两个独立上传模块、表单输入、结果展示）
- 后端API（上传、生成）
- Meta Prompt模板
- GPT-4集成（生成6个prompts）
- 图片上传和存储
- 完整的数据流程

### ⚠️ 待完成

- **图片生成API集成**: 当前使用占位图片，需要集成实际的图片生成服务

## 集成实际图片生成API

### 方法1: 使用DALL-E 3

在 `service.py` 的 `generate_image_with_gemini` 方法中：

```python
async def generate_image_with_dalle(self, prompt: str) -> str:
    """使用DALL-E 3生成图片"""
    from openai import OpenAI
    
    client = OpenAI(api_key=self.gpt_api_key)
    
    response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )
    
    image_url = response.data[0].url
    
    # 下载图片并转换为base64
    async with httpx.AsyncClient() as client:
        img_response = await client.get(image_url)
        img_base64 = base64.b64encode(img_response.content).decode('utf-8')
    
    return img_base64
```

### 方法2: 使用Midjourney或Stable Diffusion

根据具体的API文档进行集成。

### 方法3: 使用其他图片生成服务

- Stability AI
- Replicate
- 其他商业图片生成API

## 目录结构

```
scenario4_image_generation/
├── service.py          # 主要服务逻辑
├── mock_data.py        # Mock数据（用于测试）
├── prompts.txt         # Prompt模板（已废弃，现在使用代码中的META_PROMPT）
├── tmp/                # 临时文件存储目录
└── README.md           # 本文档
```

## 测试

### 前端测试

1. 访问 http://localhost:5173/scenario4
2. 上传产品白底图和包装白底图
3. 填写产品特性
4. 选择场景和人群
5. 点击"生成图片"
6. 查看生成的6张图片

### API测试

使用curl或Postman测试：

```bash
# 1. 上传产品图
curl -X POST http://localhost:8000/api/scenario4/upload \
  -F "file=@product.jpg" \
  -F "type=product"

# 2. 上传包装图
curl -X POST http://localhost:8000/api/scenario4/upload \
  -F "file=@package.jpg" \
  -F "type=package"

# 3. 生成图片
curl -X POST http://localhost:8000/api/scenario4/generate \
  -H "Content-Type: application/json" \
  -d '{
    "product_image_id": "uuid1",
    "package_image_id": "uuid2",
    "product_features": "测试产品",
    "scenes": ["日常生活场景"],
    "audiences": ["年轻潮流人群"]
  }'
```

## 配置

确保 `config/config.yaml` 中包含GPT API配置：

```yaml
ai_services:
  gpt:
    api_key: "your-gpt-api-key"
```

## 注意事项

1. **图片大小**: 建议上传的图片不超过5MB
2. **图片格式**: 支持 JPG, PNG, WEBP
3. **生成时间**: 根据使用的图片生成API，可能需要几秒到几分钟
4. **成本**: 注意图片生成API的调用成本
5. **并发**: 当前是顺序生成6张图片，可以考虑并发以提高速度

## 后续优化建议

1. 添加图片生成进度反馈
2. 支持批量生成
3. 添加图片编辑功能
4. 支持自定义prompt参数
5. 添加生成历史记录
6. 优化prompt质量

