# 图片存储到tmp目录并通过URL访问

## 修改说明

生成的图片现在保存到`tmp`目录，前端通过静态文件URL直接访问，而不是传输base64数据。

## 修改内容

### 1. 后端service.py - 保存图片到文件

**修改前**：返回base64编码
```python
# 返回base64编码的图片
img_base64 = base64.b64encode(img_bytes).decode('utf-8')
return img_base64
```

**修改后**：保存到文件，返回文件名
```python
# 生成唯一的文件名并保存到tmp目录
image_id = str(uuid.uuid4())
image_filename = f"{image_id}.png"
image_path = TMP_DIR / image_filename

# 保存图片
image.save(image_path, format='PNG')
logger.info(f"图片已保存: {image_path}")

return image_filename  # 返回文件名而不是base64
```

### 2. 后端main.py - 挂载静态文件服务

添加静态文件挂载：

```python
from fastapi.staticfiles import StaticFiles
from pathlib import Path

# 挂载scenario4的tmp目录为静态文件服务
scenario4_tmp_dir = Path(__file__).parent / "scenarios" / "scenario4_image_generation" / "tmp"
scenario4_tmp_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static/scenario4/tmp", StaticFiles(directory=str(scenario4_tmp_dir)), name="scenario4_tmp")
```

### 3. 前端Scenario4.vue - 通过URL访问图片

**修改前**：接收base64数据
```javascript
generatedImages.value = response.data.data.images || []
// images是base64数组: ["data:image/png;base64,...", ...]
```

**修改后**：转换文件名为URL
```javascript
const imageFilenames = response.data.data.images || []
generatedImages.value = imageFilenames.map(filename => {
  if (filename) {
    return `http://localhost:8000/static/scenario4/tmp/${filename}`
  }
  return null
})
// images是URL数组: ["http://localhost:8000/static/scenario4/tmp/uuid.png", ...]
```

## API返回格式

### 生成接口响应

```json
{
  "success": true,
  "message": "图片生成成功",
  "data": {
    "状态": "成功",
    "生成数量": 6,
    "images": [
      "73cfaa24-b5d1-4e61-b5ad-5dafaaa6fc93.png",
      "4d010ba5-2e80-4709-b875-3e10277fea48.png",
      "a1b2c3d4-e5f6-7890-abcd-ef1234567890.png",
      "b2c3d4e5-f6g7-8901-bcde-f12345678901.png",
      "c3d4e5f6-g7h8-9012-cdef-123456789012.png",
      "d4e5f6g7-h8i9-0123-def1-234567890123.png"
    ],
    "image_labels": [
      "Product Detail Image",
      "Product + Lifestyle Background",
      "Product Texture / Detail Close-up",
      "Raw Ingredient Image",
      "Ingredient Origin / Source Scene",
      "Ingredient Composition / Seasoning"
    ],
    "prompts": ["...", "...", ...]
  }
}
```

## 图片访问URL

生成的图片可以通过以下URL访问：

```
http://localhost:8000/static/scenario4/tmp/{filename}
```

例如：
```
http://localhost:8000/static/scenario4/tmp/73cfaa24-b5d1-4e61-b5ad-5dafaaa6fc93.png
```

## 优势

| 项目 | Base64方式 | 文件URL方式 ✅ |
|------|-----------|---------------|
| **数据传输** | 大量base64字符串（~33%膨胀） | 只传文件名（几十字节） |
| **响应大小** | 很大（可能几MB） | 很小（几KB） |
| **加载速度** | 慢 | 快 |
| **浏览器缓存** | 不支持 | 支持 |
| **下载** | 需要转换 | 直接下载URL |
| **预览** | 需要渲染 | 浏览器原生支持 |

## APIPost测试

### 步骤1：上传图片

**接口**: `POST http://localhost:8000/api/scenario4/upload`

- Body类型: `form-data`
- 字段: `file` (File类型)
- 上传两次，获取两个file_id

### 步骤2：生成图片

**接口**: `POST http://localhost:8000/api/scenario4/generate`

- Body类型: `raw` → `JSON`

```json
{
  "product_image_id": "已上传的产品图file_id",
  "package_image_id": "已上传的包装图file_id",
  "product_features": "香辣牛肉干，优质黄牛肉...",
  "scenes": ["日常生活场景"],
  "audiences": ["年轻潮流人群"]
}
```

### 步骤3：访问生成的图片

从响应中获取文件名，例如 `73cfaa24-b5d1-4e61-b5ad-5dafaaa6fc93.png`

在浏览器中访问：
```
http://localhost:8000/static/scenario4/tmp/73cfaa24-b5d1-4e61-b5ad-5dafaaa6fc93.png
```

## 目录结构

```
backend/
├── scenarios/
│   └── scenario4_image_generation/
│       └── tmp/
│           ├── 73cfaa24-b5d1-4e61-b5ad-5dafaaa6fc93.jpg  # 上传的产品图
│           ├── 4d010ba5-2e80-4709-b875-3e10277fea48.jpg  # 上传的包装图
│           ├── a1b2c3d4-e5f6-7890-abcd-ef1234567890.png  # 生成的图片1
│           ├── b2c3d4e5-f6g7-8901-bcde-f12345678901.png  # 生成的图片2
│           ├── c3d4e5f6-g7h8-9012-cdef-123456789012.png  # 生成的图片3
│           ├── d4e5f6g7-h8i9-0123-def1-234567890123.png  # 生成的图片4
│           ├── e5f6g7h8-i9j0-1234-ef12-345678901234.png  # 生成的图片5
│           └── f6g7h8i9-j0k1-2345-f123-456789012345.png  # 生成的图片6
```

## 前端展示

```vue
<template>
  <div class="image-item">
    <h3>1. Product Detail Image</h3>
    <img 
      v-if="generatedImages[0]" 
      :src="generatedImages[0]" 
      alt="Product Detail Image" 
      class="generated-image"
    >
    <!-- URL: http://localhost:8000/static/scenario4/tmp/uuid.png -->
  </div>
</template>
```

## 下载图片

```javascript
const downloadImage = (imageUrl, name) => {
  const link = document.createElement('a')
  link.href = imageUrl  // 直接使用URL
  link.download = `${name}_${Date.now()}.png`
  link.click()
}
```

## 清理旧文件（可选）

可以定期清理tmp目录中的旧文件：

```python
# 添加清理任务
import time
from pathlib import Path

def cleanup_old_files(directory: Path, days=7):
    """删除7天前的文件"""
    now = time.time()
    for file_path in directory.glob("*.png"):
        if file_path.is_file():
            file_age = now - file_path.stat().st_mtime
            if file_age > days * 86400:  # 7天 = 7*24*60*60秒
                file_path.unlink()
                logger.info(f"删除旧文件: {file_path}")
```

## 注意事项

1. **CORS**: 静态文件服务自动继承FastAPI的CORS配置
2. **性能**: 大量图片访问不会影响主API性能
3. **存储**: 注意磁盘空间，建议定期清理
4. **安全**: tmp目录只读，用户无法上传恶意文件到此目录

---

**修改时间**: 2026-01-12
**修改文件**: 
- `service.py` - 保存图片到文件
- `main.py` - 挂载静态文件服务
- `Scenario4.vue` - 通过URL访问图片

