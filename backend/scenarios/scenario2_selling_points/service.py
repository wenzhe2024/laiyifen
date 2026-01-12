from pathlib import Path
from typing import List, Dict, Any
import uuid
import logging
from openai import OpenAI
import json
import yaml
import PyPDF2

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
        logger.info(f"Scenario2 文件存储目录: {TMP_DIR}")
    
    async def save_file(self, file_content: bytes, filename: str) -> str:
        """保存文件到tmp目录"""
        try:
            file_id = str(uuid.uuid4())
            file_ext = Path(filename).suffix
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


class SellingPointsGenerator:
    """商品卖点生成器"""
    
    def __init__(self):
        self.file_storage = FileStorage()
        
        # 从config.yaml读取配置
        config = get_config()
        gpt_config = config.get('ai_services', {}).get('gpt', {})
        api_key = gpt_config.get('api_key')
        
        if not api_key:
            raise ValueError("配置文件中未找到GPT API key")
        
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-5.2"  # 使用GPT-5.2
        
        logger.info(f"SellingPointsGenerator初始化完成，使用模型: {self.model}")
    
    async def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """保存上传的文件"""
        return await self.file_storage.save_file(file_content, filename)
    
    def extract_file_content(self, file_path: Path) -> str:
        """
        提取文件内容，支持PDF、TXT等格式
        
        Args:
            file_path: 文件路径
            
        Returns:
            提取的文本内容
        """
        file_ext = file_path.suffix.lower()
        
        try:
            # 处理PDF文件
            if file_ext == '.pdf':
                logger.info(f"正在读取PDF文件: {file_path.name}")
                text_content = []
                
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    num_pages = len(pdf_reader.pages)
                    logger.info(f"PDF文件共 {num_pages} 页")
                    
                    for page_num in range(num_pages):
                        page = pdf_reader.pages[page_num]
                        text = page.extract_text()
                        if text.strip():
                            text_content.append(text)
                
                content = "\n\n".join(text_content)
                logger.info(f"成功从PDF提取文本，共 {len(content)} 字符")
                return content
            
            # 处理文本文件
            elif file_ext in ['.txt', '.text']:
                logger.info(f"正在读取文本文件: {file_path.name}")
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            
            # 其他文件类型
            else:
                logger.warning(f"不支持的文件格式: {file_ext}")
                return f"文件: {file_path.name}, 格式: {file_ext}, 大小: {file_path.stat().st_size} bytes"
                
        except Exception as e:
            logger.error(f"提取文件内容失败: {e}")
            return f"文件: {file_path.name}, 读取失败: {str(e)}"
    
    async def generate_selling_points(self, file_ids: List[str]) -> Dict[str, Any]:
        """
        基于上传的文件生成商品卖点
        
        Args:
            file_ids: 文件ID列表
            
        Returns:
            生成的卖点文案
        """
        try:
            # Step 1: 读取所有文件内容
            all_content = []
            for file_id in file_ids:
                file_path = self.file_storage.get_file_path(file_id)
                logger.info(f"读取文件: {file_path.name}")
                content = self.extract_file_content(file_path)
                all_content.append(f"文件名: {file_path.name}\n内容:\n{content}")
            
            combined_content = "\n\n---\n\n".join(all_content)
            
            logger.info("开始调用GPT-5.2生成商品卖点...")
            
            # Step 2: 调用GPT生成卖点
            system_prompt = """你是一位专业的商品文案撰写专家，擅长根据商品基础资料生成吸引人的卖点文案。
请基于提供的商品资料（成分、口味、规格、产地、工艺等），生成符合品牌调性的商品卖点文案。

要求：
1. 突出商品的核心优势和特色
2. 文案简洁有力，易于理解，字数控制在200字以内
3. 适合用于商品详情页、上新物料、内部选品参考
4. 生成完整的、结构化的卖点文案，包含核心卖点列表和详细描述"""
            
            user_prompt = f"""请基于以下商品资料，生成商品卖点文案：

{combined_content}

请生成吸引人的、完整的商品卖点文案。"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7
            )
            
            selling_points_text = response.choices[0].message.content
            
            logger.info("商品卖点生成成功")
            
            return {
                "状态": "成功",
                "文件数量": len(file_ids),
                "卖点文案": selling_points_text
            }
            
        except Exception as e:
            logger.error(f"生成卖点失败: {e}")
            raise Exception(f"生成卖点失败: {str(e)}")


# 全局文件存储实例
file_storage_scenario2 = FileStorage()

