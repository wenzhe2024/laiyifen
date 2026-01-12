"""
场景3：商品规格书编写
"""
import logging
from typing import List, Dict, Any
from pathlib import Path
import uuid
import os

logger = logging.getLogger(__name__)

# 配置目录
TMP_DIR = Path(__file__).parent / "tmp"
TEMPLATE_FILE = Path(__file__).parent / "新品引进产品信息登记表.xls"


class FileStorage:
    """文件存储管理"""
    
    def __init__(self):
        TMP_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"Scenario3 文件存储目录: {TMP_DIR}")
    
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


class ProductSpecService:
    """商品规格书生成服务"""
    
    def __init__(self):
        self.file_storage = FileStorage()
        logger.info(f"ProductSpecService初始化完成")
    
    async def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """保存上传的文件"""
        return await self.file_storage.save_file(file_content, filename)
    
    async def generate_excel(self, file_ids: List[str]) -> Dict[str, Any]:
        """
        生成产品信息登记表Excel
        
        Args:
            file_ids: 文件ID列表
            
        Returns:
            生成的Excel文件ID和路径
        """
        try:
            # 导入extract_and_fill模块
            from .extract_and_fill import batch_process_files
            
            # Step 1: 获取所有上传的文件路径
            input_files = []
            for file_id in file_ids:
                file_path = self.file_storage.get_file_path(file_id)
                input_files.append(str(file_path))
                logger.info(f"输入文件: {file_path.name}")
            
            # Step 2: 生成输出文件路径
            output_file_id = str(uuid.uuid4())
            output_filename = f"{output_file_id}.xls"
            output_path = TMP_DIR / output_filename
            
            logger.info(f"开始生成Excel: {output_path}")
            
            # Step 3: 调用批量处理函数
            success = batch_process_files(
                input_files=input_files,
                excel_template=str(TEMPLATE_FILE),
                output_path=str(output_path)
            )
            
            if not success:
                raise Exception("Excel生成失败")
            
            logger.info(f"Excel生成成功: {output_path}")
            
            return {
                "file_id": output_file_id,
                "filename": "新品引进产品信息登记表_已填充.xls",
                "path": str(output_path),
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"生成Excel失败: {e}")
            import traceback
            traceback.print_exc()
            raise Exception(f"生成Excel失败: {str(e)}")
    
    def get_excel_path(self, file_id: str) -> Path:
        """获取生成的Excel文件路径"""
        excel_path = TMP_DIR / f"{file_id}.xls"
        if not excel_path.exists():
            raise FileNotFoundError(f"Excel文件不存在: {file_id}")
        return excel_path


# 全局文件存储实例
file_storage_scenario3 = FileStorage()

