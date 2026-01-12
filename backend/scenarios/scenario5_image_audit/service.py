"""
场景5：商品图片审核
"""
import logging
from typing import List
from pathlib import Path
from services import ai_manager

logger = logging.getLogger(__name__)

class ImageAuditService:
    """商品图片审核服务"""
    
    def __init__(self):
        self.ai_service = ai_manager.get_service('gpt')
        self.prompt_template = self._load_prompt()
    
    def _load_prompt(self) -> str:
        """加载提示词模板"""
        prompts_file = Path(__file__).parent / "prompts.txt"
        try:
            with open(prompts_file, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.warning(f"加载prompts失败: {e}")
            return ""
    
    async def audit_images(self, files: List, platform: str = "全平台") -> dict:
        """
        审核商品图片
        
        Args:
            files: 上传的图片文件列表
            platform: 目标平台
            
        Returns:
            包含审核结果的字典
        """
        try:
            results = []
            
            for file in files:
                # 构建prompt（实际应该先分析图片内容）
                prompt = self.prompt_template.replace('{image_description}', f'图片文件：{file.filename}')
                prompt = prompt.replace('{platform}', platform)
                
                # 调用AI审核
                audit_result = await self.ai_service.generate_text(prompt, temperature=0.3, max_tokens=400)
                
                # 解析结果（简化处理）
                is_pass = '通过' in audit_result
                
                results.append({
                    "filename": file.filename,
                    "status": "pass" if is_pass else "fail",
                    "issues": [] if is_pass else ["需要人工复核"],
                    "details": audit_result
                })
            
            return {
                "results": results
            }
            
        except Exception as e:
            logger.error(f"审核商品图片失败: {str(e)}")
            raise

