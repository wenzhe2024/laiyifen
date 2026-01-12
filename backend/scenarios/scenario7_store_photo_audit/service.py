"""
场景7：AI返图审核
"""
import logging
from typing import List
from pathlib import Path
from services import ai_manager

logger = logging.getLogger(__name__)

class StorePhotoAuditService:
    """门店照片审核服务"""
    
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
    
    async def audit_store_photos(self, files: List) -> dict:
        """
        审核门店照片
        
        Args:
            files: 上传的门店照片文件列表
            
        Returns:
            包含审核结果的字典
        """
        try:
            results = []
            audit_types = ["陈列规范", "物料齐全", "环境卫生"]
            
            for idx, file in enumerate(files):
                audit_type = audit_types[idx % len(audit_types)]
                
                # 构建prompt
                prompt = self.prompt_template.replace('{image_description}', f'门店照片：{file.filename}')
                prompt = prompt.replace('{audit_type}', audit_type)
                
                # 调用AI审核
                audit_result = await self.ai_service.generate_text(prompt, temperature=0.3, max_tokens=400)
                
                # 解析结果
                is_pass = '通过' in audit_result
                
                results.append({
                    "filename": file.filename,
                    "audit_type": audit_type,
                    "status": "pass" if is_pass else "fail",
                    "issues": [] if is_pass else ["需要整改"],
                    "details": audit_result
                })
            
            return {
                "results": results
            }
            
        except Exception as e:
            logger.error(f"审核门店照片失败: {str(e)}")
            raise

