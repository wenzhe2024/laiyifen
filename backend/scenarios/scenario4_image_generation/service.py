"""
场景4：商品图片制作
使用Gemini 3 Pro Image Preview生成商品图片
"""
from pathlib import Path
from typing import List, Dict, Any, Optional
import uuid
import logging
import base64
import yaml
import httpx
import asyncio
from PIL import Image
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

# 配置目录
TMP_DIR = Path(__file__).parent / "tmp"

def get_config():
    """读取配置文件"""
    config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


class FileStorage:
    """文件存储管理"""
    
    def __init__(self):
        TMP_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"Scenario4 文件存储目录: {TMP_DIR}")
    
    async def save_file(self, file_content: bytes, filename: str) -> str:
        """保存文件到tmp目录"""
        try:
            file_id = str(uuid.uuid4())
            file_ext = Path(filename).suffix
            # 简单的文件名：file_id + 扩展名
            save_filename = f"{file_id}{file_ext}"
            save_path = TMP_DIR / save_filename
            
            with open(save_path, 'wb') as f:
                f.write(file_content)
            
            logger.info(f"文件已保存: {filename} -> {save_path} (size: {len(file_content)} bytes)")
            return file_id
        except Exception as e:
            logger.error(f"保存文件失败: {e}")
            raise Exception(f"保存文件失败: {str(e)}")
    
    def get_file_path(self, file_id: str) -> Path:
        """根据file_id获取文件路径"""
        for file_path in TMP_DIR.glob(f"{file_id}.*"):
            return file_path
        raise FileNotFoundError(f"文件不存在: {file_id}")
    
    def delete_file(self, file_id: str) -> bool:
        """删除文件"""
        try:
            file_path = self.get_file_path(file_id)
            file_path.unlink()
            logger.info(f"文件已删除: {file_id}")
            return True
        except FileNotFoundError:
            logger.warning(f"文件不存在: {file_id}")
            return False


class ImageGenerationService:
    """商品图片生成服务"""
    
    # Meta prompt模板
    META_PROMPT = """You are a senior commercial visual art director and expert prompt engineer specializing in nano banana pro image generation. Your task is to generate SIX DISTINCT, HIGH-QUALITY English image-generation prompts for nano banana pro, based on the provided inputs. Each prompt must correspond to a different commercial image type and must be directly usable in nano banana pro without modification.

====================
INPUTS
====================

Product Description:
{product_features}

Scene:
{scenes}

Target Audience:
{audiences}

====================
REFERENCE IMAGE RULES (CRITICAL)
====================

You must strictly follow these reference image requirements when generating each prompt:

1. Prompt 1 (Product Detail Image):
   - MUST explicitly reference TWO images:
     - One product reference image (actual product)
     - One packaging reference image
   - Clearly instruct how each reference image should be used

2. Prompt 2 (Product + Lifestyle Background Image):
   - MUST explicitly reference ONE product reference image
   - No packaging reference image

3. Prompt 3 (Product Texture / Detail Close-up):
   - MUST explicitly reference ONE product reference image
   - Focus on texture and thinness

4. Prompt 4 (Raw Ingredient Image):
   - MUST NOT reference any images
   - Generate content entirely from description

5. Prompt 5 (Ingredient Origin / Source Scene):
   - MUST NOT reference any images
   - Generate content entirely from description

6. Prompt 6 (Ingredient Composition / Seasoning Image):
   - MUST NOT reference any images
   - Generate content entirely from description

For prompts that require reference images, you MUST explicitly include phrases such as:
- "Use the product from the reference image"
- "Use the packaging from the reference image"
- "Keep the original appearance, texture, color, and proportions"

====================
REQUIRED OUTPUT PROMPTS
====================

You must generate EXACTLY six prompts, in the following order and with the following purposes:

1. Product Detail Image
   - Product + packaging
   - Rich composition, props, and environment
   - Clear hierarchy and commercial layout
   - Suitable for e-commerce product detail pages

2. Product + Lifestyle Background Image
   - Transform white background product into a lifestyle scene
   - Keep original product appearance, texture, and proportions
   - Emphasize atmosphere and scene integration

3. Product Texture / Detail Close-up
   - Extreme focus on texture, thinness, crispness, or material quality
   - Hand interaction if appropriate
   - Minimal background, strong detail emphasis

4. Raw Ingredient Image
   - Showcase raw materials derived from the product description
   - Professional food photography style
   - Emphasize freshness, quality, and nutrition

5. Ingredient Origin / Source Scene
   - Natural or pastoral scene representing ingredient origin
   - Emotional, storytelling-oriented composition
   - Convey authenticity, premium sourcing, and trust

6. Ingredient Composition / Seasoning Image
   - Minimalist or white background
   - Ingredients such as meat, salt, pepper, spices
   - Clean, premium, studio photography aesthetic

====================
GLOBAL PROMPT RULES (VERY IMPORTANT)
====================

- Each prompt must be:
  - Written in clear, structured English
  - Optimized specifically for nano banana pro
  - Framed as professional commercial product photography
  - Self-contained and independent

- For all prompts, explicitly define:
  - Main subject (hero object)
  - Secondary elements and props
  - Composition and camera angle
  - Lighting direction, softness, and tone
  - Background depth and atmosphere
  - Overall photography style

- Scene adaptation:
  - Daily life: warm lighting, wood textures, cozy lifestyle mood
  - Business office: clean surfaces, minimal props, neutral lighting
  - Outdoor leisure: natural daylight, grass, wood, open-air feeling

- Audience adaptation:
  - Young trendy: modern, clean, high-contrast, minimalist
  - Family-oriented: warm, realistic, approachable
  - Quality lifestyle: premium, calm, natural, high-end

- Text overlay (if included):
  - Specify Chinese text explicitly
  - Define placement, color, and hierarchy
  - Keep text readable and commercial

- Style keywords to prefer:
  - "professional product photography"
  - "high-end food photography"
  - "lifestyle commercial photography"
  - "studio lighting"

- Avoid abstract, painterly, or artistic styles

====================
OUTPUT FORMAT (STRICT)
====================

Output exactly six sections in this format:

### Prompt 1: Product Detail Image
<full prompt text>

### Prompt 2: Product + Lifestyle Background Image
<full prompt text>

### Prompt 3: Product Texture / Detail Close-up
<full prompt text>

### Prompt 4: Raw Ingredient Image
<full prompt text>

### Prompt 5: Ingredient Origin / Source Scene
<full prompt text>

### Prompt 6: Ingredient Composition / Seasoning Image
<full prompt text>

Do not include explanations, comments, or any extra text outside of the six prompts."""
    
    def __init__(self):
        self.file_storage = FileStorage()
        
        # 从config.yaml读取GPT配置（用于生成prompts）
        config = get_config()
        gpt_config = config.get('ai_services', {}).get('gpt', {})
        self.gpt_api_key = gpt_config.get('api_key')
        
        # Gemini API配置
        self.gemini_api_key = "AIzaSyBa0zFcYEmsiWWlFup1XSDK7l90xinhdMw"
        self.gemini_model = "gemini-3-pro-image-preview"
        
        # 初始化Gemini客户端
        self.gemini_client = genai.Client(api_key=self.gemini_api_key)
        
        if not self.gpt_api_key:
            raise ValueError("配置文件中未找到GPT API key")
        
        logger.info(f"ImageGenerationService初始化完成")
    
    async def save_uploaded_image(self, file_content: bytes, filename: str) -> str:
        """保存上传的图片"""
        return await self.file_storage.save_file(file_content, filename)
    
    async def generate_prompts_with_gpt(
        self,
        product_features: str,
        scenes: List[str],
        audiences: List[str]
    ) -> List[str]:
        """
        使用GPT生成6个图片生成prompts
        
        Returns:
            包含6个prompt的列表
        """
        try:
            logger.info("开始使用GPT生成图片prompts...")
            
            # 构建meta prompt
            meta_prompt = self.META_PROMPT.format(
                product_features=product_features,
                scenes=", ".join(scenes),
                audiences=", ".join(audiences)
            )
            
            # 调用GPT API
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.gpt_api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "gpt-5.2",
                        "messages": [
                            {"role": "user", "content": meta_prompt}
                        ],
                        "temperature": 0.7,
                        "max_completion_tokens": 3000
                    }
                )
                
                if response.status_code != 200:
                    raise Exception(f"GPT API错误: {response.text}")
                
                result = response.json()
                prompts_text = result['choices'][0]['message']['content']
                
                logger.info(f"GPT生成的prompts:\n{prompts_text}")
                
                # 解析6个prompts
                prompts = self._parse_prompts(prompts_text)
                
                if len(prompts) != 6:
                    raise Exception(f"生成的prompts数量不正确，期望6个，实际{len(prompts)}个")
                
                return prompts
                
        except Exception as e:
            logger.error(f"GPT生成prompts失败: {e}")
            raise Exception(f"生成prompts失败: {str(e)}")
    
    def _parse_prompts(self, prompts_text: str) -> List[str]:
        """解析GPT返回的6个prompts"""
        prompts = []
        lines = prompts_text.split('\n')
        current_prompt = []
        in_prompt = False
        
        for line in lines:
            if line.startswith('### Prompt'):
                if current_prompt and in_prompt:
                    prompts.append('\n'.join(current_prompt).strip())
                    current_prompt = []
                in_prompt = True
            elif in_prompt and line.strip():
                current_prompt.append(line)
        
        # 添加最后一个prompt
        if current_prompt:
            prompts.append('\n'.join(current_prompt).strip())
        
        return prompts
    
    async def generate_image_with_gemini(
        self,
        prompt: str,
        reference_images: Optional[List[Path]] = None
    ) -> Optional[str]:
        """
        使用Gemini 3 Pro Image Preview生成图片（使用Google官方SDK）
        
        Args:
            prompt: 图片生成提示词
            reference_images: 参考图片的路径列表（可选）
            
        Returns:
            生成的图片文件名（如果成功）或None（如果失败）
        """
        try:
            logger.info(f"开始生成图片，prompt长度: {len(prompt)}")
            logger.info(f"参考图片数量: {len(reference_images) if reference_images else 0}")
            
            # 准备内容列表
            contents = [prompt]
            
            # 如果有参考图片，加载并添加到contents
            if reference_images:
                for img_path in reference_images:
                    logger.info(f"加载参考图片: {img_path}")
                    image = Image.open(img_path)
                    contents.append(image)
            
            # 调用Gemini API生成图片
            logger.info(f"调用Gemini API，model: {self.gemini_model}")
            response = self.gemini_client.models.generate_content(
                model=self.gemini_model,
                contents=contents,
            )
            
            # 处理响应，提取生成的图片
            for part in response.parts:
                if part.inline_data is not None:
                    logger.info("成功生成图片")
                    # 获取生成的图片
                    image = part.as_image()
                    
                    # 生成唯一的文件名并保存到tmp目录
                    image_id = str(uuid.uuid4())
                    image_filename = f"{image_id}.png"
                    image_path = TMP_DIR / image_filename
                    
                    # 保存图片
                    image.save(str(image_path))
                    logger.info(f"图片已保存: {image_path}")
                    
                    return image_filename
            
            # 如果没有生成图片，返回None
            logger.warning("Gemini API未返回图片数据")
            return None
                
        except Exception as e:
            logger.error(f"生成图片失败: {e}", exc_info=True)
            # 返回None表示失败
            return None
    
    async def generate_images(
        self,
        product_image_id: str,
        package_image_id: str,
        product_features: str,
        scenes: List[str],
        audiences: List[str]
    ) -> Dict[str, Any]:
        """
        生成6张商品图片
        
        Args:
            product_image_id: 产品白底图ID
            package_image_id: 包装白底图ID
            product_features: 产品特性描述
            scenes: 场景类别列表
            audiences: 人群分类列表
            
        Returns:
            包含6张生成图片的字典
        """
        try:
            # Step 1: 读取上传的图片路径
            product_image_path = self.file_storage.get_file_path(product_image_id)
            package_image_path = self.file_storage.get_file_path(package_image_id)
            
            logger.info(f"产品图片路径: {product_image_path}")
            logger.info(f"包装图片路径: {package_image_path}")
            
            # Step 2: 使用GPT生成6个prompts
            prompts = await self.generate_prompts_with_gpt(
                product_features,
                scenes,
                audiences
            )
            
            logger.info(f"成功生成{len(prompts)}个prompts")
            
            # Step 3: 使用Gemini生成6张图片
            generated_images = []
            image_labels = [
                "Product Detail Image",
                "Product + Lifestyle Background",
                "Product Texture / Detail Close-up",
                "Raw Ingredient Image",
                "Ingredient Origin / Source Scene",
                "Ingredient Composition / Seasoning"
            ]
            
            # Prompt 1: 需要产品图和包装图
            logger.info("生成图片1: Product Detail Image")
            img1_filename = await self.generate_image_with_gemini(
                prompts[0],
                [product_image_path, package_image_path]
            )
            generated_images.append(img1_filename)  # 可能是文件名或None
            
            # Prompt 2: 需要产品图
            logger.info("生成图片2: Product + Lifestyle Background")
            img2_filename = await self.generate_image_with_gemini(
                prompts[1],
                [product_image_path]
            )
            generated_images.append(img2_filename)
            
            # Prompt 3: 需要产品图
            logger.info("生成图片3: Product Texture / Detail Close-up")
            img3_filename = await self.generate_image_with_gemini(
                prompts[2],
                [product_image_path]
            )
            generated_images.append(img3_filename)
            
            # Prompt 4-6: 不需要参考图片
            logger.info("生成图片4: Raw Ingredient Image")
            img4_filename = await self.generate_image_with_gemini(prompts[3])
            generated_images.append(img4_filename)
            
            logger.info("生成图片5: Ingredient Origin / Source Scene")
            img5_filename = await self.generate_image_with_gemini(prompts[4])
            generated_images.append(img5_filename)
            
            logger.info("生成图片6: Ingredient Composition / Seasoning")
            img6_filename = await self.generate_image_with_gemini(prompts[5])
            generated_images.append(img6_filename)
            
            logger.info("所有图片生成完成")
            
            # 返回详细的结果
            return {
                "状态": "成功",
                "生成数量": len(generated_images),
                "images": generated_images,
                "image_labels": image_labels,
                "prompts": prompts,  # 返回生成的prompts供用户查看
            }
            
        except Exception as e:
            logger.error(f"生成图片失败: {e}")
            raise Exception(f"生成图片失败: {str(e)}")


# 全局文件存储实例
file_storage_scenario4 = FileStorage()

# 全局服务实例（可选）
# image_generation_service = ImageGenerationService()
