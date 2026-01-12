# 使用Google官方SDK集成Gemini API

## 修改说明

根据Google官方文档，使用`google-genai` SDK来调用Gemini 3 Pro Image Preview API，不需要手动转换图片为base64。

## 主要改动

### 1. 添加依赖

需要安装以下Python包：

```bash
pip install google-genai pillow
```

### 2. 导入修改

```python
from PIL import Image
from google import genai
from google.genai import types
```

### 3. 初始化Gemini客户端

```python
def __init__(self):
    # ...
    self.gemini_api_key = "AIzaSyBa0zFcYEmsiWWlFup1XSDK7l90xinhdMw"
    self.gemini_model = "gemini-3-pro-image-preview"
    
    # 初始化Gemini客户端
    self.gemini_client = genai.Client(api_key=self.gemini_api_key)
```

### 4. 图片生成方法改造

**之前的方式** (复杂，需要base64转换):
```python
async def generate_image_with_gemini(
    self,
    prompt: str,
    reference_images: Optional[List[str]] = None  # base64编码的图片
) -> str:
    # 需要将图片编码为base64
    product_image_base64 = self.encode_image_to_base64(product_image_path)
    
    # 构建复杂的JSON结构
    contents = []
    for img_base64 in reference_images:
        contents.append({
            "parts": [{
                "inline_data": {
                    "mime_type": "image/png",
                    "data": img_base64
                }
            }]
        })
    
    # 使用httpx手动调用REST API
    async with httpx.AsyncClient(timeout=180.0) as client:
        response = await client.post(url, json=data)
        # 复杂的响应解析...
```

**现在的方式** (简单，直接使用SDK):
```python
async def generate_image_with_gemini(
    self,
    prompt: str,
    reference_images: Optional[List[Path]] = None  # 图片路径
) -> str:
    # 准备内容列表
    contents = [prompt]
    
    # 直接加载图片对象，不需要base64转换
    if reference_images:
        for img_path in reference_images:
            image = Image.open(img_path)  # 直接使用PIL加载
            contents.append(image)
    
    # 使用SDK调用，非常简单！
    response = self.gemini_client.models.generate_content(
        model=self.gemini_model,
        contents=contents,
    )
    
    # 处理响应
    for part in response.parts:
        if part.inline_data is not None:
            image = part.as_image()  # SDK提供的便捷方法
            
            # 转换为base64返回
            import io
            buffer = io.BytesIO()
            image.save(buffer, format='PNG')
            img_bytes = buffer.getvalue()
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            
            return img_base64
```

## 优势对比

| 项目 | 之前 | 现在 |
|------|------|------|
| **依赖** | httpx手动调用REST API | 使用官方SDK |
| **图片输入** | 需要预先转base64 | 直接传Path或Image对象 |
| **代码量** | ~100行（包含注释掉的代码） | ~60行 |
| **易读性** | 复杂的JSON结构 | 简洁的Python对象 |
| **错误处理** | 手动解析HTTP错误 | SDK自动处理 |
| **类型安全** | 字符串和字典 | 类型化的对象 |

## 调用示例

```python
# 生成带参考图片的图片
prompt = "Create a picture of my product in a fancy restaurant"
reference_images = [
    Path("product.jpg"),
    Path("package.jpg")
]

image_base64 = await service.generate_image_with_gemini(
    prompt=prompt,
    reference_images=reference_images
)

# 生成不带参考图片的图片
prompt = "Show fresh ingredients on a white background"
image_base64 = await service.generate_image_with_gemini(
    prompt=prompt
)
```

## 完整流程

### Scenario4的图片生成流程

1. **用户上传图片** → 保存到tmp目录 → 获取file_id
2. **填写表单** → 产品特性、场景、人群
3. **生成prompts** → GPT-4生成6个专业prompts
4. **生成图片** → 对每个prompt调用Gemini API:
   - Prompt 1: 使用product.jpg + package.jpg
   - Prompt 2: 使用product.jpg  
   - Prompt 3: 使用product.jpg
   - Prompt 4-6: 不使用参考图片
5. **返回结果** → 6张base64编码的PNG图片

## 数据流图

```
用户上传
  ↓
临时文件 (tmp/uuid.jpg)
  ↓
获取Path对象
  ↓
PIL.Image.open() 加载图片
  ↓
组装contents = [prompt, image1, image2]
  ↓
genai.Client.generate_content()
  ↓
response.parts[0].as_image()
  ↓
转换为base64
  ↓
返回给前端
```

## 错误处理

```python
try:
    response = self.gemini_client.models.generate_content(...)
    # 处理响应
except Exception as e:
    logger.error(f"生成图片失败: {e}", exc_info=True)
    # 返回占位符而不是抛出异常
    return placeholder_image
```

## requirements.txt

确保在requirements.txt中添加：

```txt
google-genai>=0.1.0
pillow>=10.0.0
```

## 配置检查

确保有Gemini API key：

```python
self.gemini_api_key = "AIzaSyBa0zFcYEmsiWWlFup1XSDK7l90xinhdMw"
```

## 测试

```bash
# 安装依赖
pip install google-genai pillow

# 运行后端
python run.py

# 测试API
# 1. 上传图片获取file_id
# 2. 调用生成接口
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

## 注意事项

1. **API配额**: Gemini API有使用限制，注意配额
2. **超时设置**: 图片生成可能需要较长时间（30-60秒/张）
3. **错误处理**: 当API失败时返回占位符，避免整个流程中断
4. **并发控制**: 6张图片按顺序生成，避免并发过多导致API限流

## 日志输出示例

```
开始生成图片，prompt长度: 523
参考图片数量: 2
加载参考图片: /path/to/tmp/uuid1.jpg
加载参考图片: /path/to/tmp/uuid2.jpg
调用Gemini API，model: gemini-3-pro-image-preview
成功生成图片
```

---

**修改时间**: 2026-01-12
**修改文件**: `backend/scenarios/scenario4_image_generation/service.py`
**参考文档**: Google Gemini API官方文档

