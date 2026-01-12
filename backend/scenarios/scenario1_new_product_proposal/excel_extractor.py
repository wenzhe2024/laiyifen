"""
Excel文件内容提取模块
"""
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import openpyxl
import xlrd
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


class ExcelExtractor:
    """Excel内容提取器"""
    
    # 字段映射关系：目标字段 -> 可能的Excel列名
    FIELD_MAPPINGS = {
        "product_name": ["产品名称", "商品名称", "品名", "产品", "SKU名称", "名称"],
        "product_code": ["产品编号", "商品编号", "编号", "SKU编号", "货号", "产品代码"],
        "multi_supplier_type": ["一品多商类型", "供应商类型", "供应模式"],
        "category": ["品类", "类别", "分类", "产品类别"],
        "sap_category": ["原SAP分类", "SAP分类", "SAP类别"],
        "spu_type": ["SPU类型", "类型", "产品类型"],
        "price": ["价格", "单价", "零售价", "建议零售价"],
        "channel": ["渠道", "销售渠道", "经销渠道"]
    }
    
    def __init__(self, ai_service=None):
        """
        初始化提取器
        
        Args:
            ai_service: AI服务，用于智能提取（可选）
        """
        self.ai_service = ai_service
    
    async def extract_from_files(self, file_paths: List[str]) -> Dict[str, Any]:
        """
        从多个Excel文件中提取信息
        
        Args:
            file_paths: Excel文件路径列表
            
        Returns:
            提取结果字典
        """
        all_products = []
        extraction_log = {
            "total_files": len(file_paths),
            "success_files": 0,
            "failed_files": 0,
            "total_products": 0,
            "method_used": "rule_based",
            "errors": []
        }
        
        for file_path in file_paths:
            try:
                products = await self._extract_from_single_file(file_path)
                all_products.extend(products)
                extraction_log["success_files"] += 1
                logger.info(f"成功提取文件: {file_path}, 产品数: {len(products)}")
            except Exception as e:
                extraction_log["failed_files"] += 1
                extraction_log["errors"].append({
                    "file": str(file_path),
                    "error": str(e)
                })
                logger.error(f"提取文件失败: {file_path}, 错误: {e}")
        
        extraction_log["total_products"] = len(all_products)
        
        return {
            "products": all_products,
            "extraction_log": extraction_log
        }
    
    async def _extract_from_single_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        从单个Excel文件提取信息
        
        Args:
            file_path: Excel文件路径
            
        Returns:
            产品信息列表
        """
        file_path = Path(file_path)
        file_ext = file_path.suffix.lower()
        
        if file_ext == '.xlsx':
            return await self._extract_from_xlsx(file_path)
        elif file_ext == '.xls':
            return await self._extract_from_xls(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
    
    async def _extract_from_xlsx(self, file_path: Path) -> List[Dict[str, Any]]:
        """从.xlsx文件提取"""
        products = []
        
        try:
            workbook = openpyxl.load_workbook(file_path, data_only=True)
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                
                # 跳过空sheet
                if sheet.max_row <= 1:
                    continue
                
                # 提取这个sheet的数据
                sheet_products = await self._extract_from_sheet_xlsx(
                    sheet, str(file_path), sheet_name
                )
                products.extend(sheet_products)
            
            workbook.close()
        except Exception as e:
            logger.error(f"读取xlsx文件失败: {file_path}, 错误: {e}")
            raise
        
        return products
    
    async def _extract_from_sheet_xlsx(
        self, 
        sheet, 
        file_path: str, 
        sheet_name: str
    ) -> List[Dict[str, Any]]:
        """从xlsx的sheet中提取数据"""
        products = []
        
        # 读取表头（假设在第一行）
        headers = []
        for cell in sheet[1]:
            header = str(cell.value).strip() if cell.value else ""
            headers.append(header)
        
        if not headers:
            return products
        
        # 建立字段映射
        field_column_map = self._build_field_mapping(headers)
        
        # 如果映射失败太多，尝试AI辅助提取
        if len(field_column_map) < 3 and self.ai_service:
            logger.info(f"规则匹配字段较少，尝试AI辅助提取: {sheet_name}")
            # TODO: 实现AI辅助提取
            pass
        
        # 逐行提取数据
        for row_idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
            product = self._extract_product_from_row(
                row, headers, field_column_map, file_path, sheet_name, row_idx
            )
            if product and product.get("product_name"):  # 至少需要有产品名称
                products.append(product)
        
        return products
    
    async def _extract_from_xls(self, file_path: Path) -> List[Dict[str, Any]]:
        """从.xls文件提取"""
        products = []
        
        try:
            workbook = xlrd.open_workbook(file_path)
            
            for sheet_idx in range(workbook.nsheets):
                sheet = workbook.sheet_by_index(sheet_idx)
                
                if sheet.nrows <= 1:
                    continue
                
                # 提取这个sheet的数据
                sheet_products = await self._extract_from_sheet_xls(
                    sheet, str(file_path), sheet.name
                )
                products.extend(sheet_products)
        except Exception as e:
            logger.error(f"读取xls文件失败: {file_path}, 错误: {e}")
            raise
        
        return products
    
    async def _extract_from_sheet_xls(
        self, 
        sheet, 
        file_path: str, 
        sheet_name: str
    ) -> List[Dict[str, Any]]:
        """从xls的sheet中提取数据"""
        products = []
        
        # 读取表头
        headers = []
        if sheet.nrows > 0:
            for col_idx in range(sheet.ncols):
                cell_value = sheet.cell_value(0, col_idx)
                header = str(cell_value).strip() if cell_value else ""
                headers.append(header)
        
        if not headers:
            return products
        
        # 建立字段映射
        field_column_map = self._build_field_mapping(headers)
        
        # 逐行提取数据
        for row_idx in range(1, sheet.nrows):
            row = [sheet.cell_value(row_idx, col_idx) for col_idx in range(sheet.ncols)]
            product = self._extract_product_from_row(
                row, headers, field_column_map, file_path, sheet_name, row_idx + 1
            )
            if product and product.get("product_name"):
                products.append(product)
        
        return products
    
    def _build_field_mapping(self, headers: List[str]) -> Dict[str, int]:
        """
        建立字段映射关系
        
        Args:
            headers: Excel表头列表
            
        Returns:
            字段到列索引的映射
        """
        field_column_map = {}
        
        for target_field, possible_names in self.FIELD_MAPPINGS.items():
            best_match_idx = -1
            best_match_score = 0.0
            
            for idx, header in enumerate(headers):
                if not header:
                    continue
                
                # 精确匹配
                if header in possible_names:
                    field_column_map[target_field] = idx
                    break
                
                # 模糊匹配
                for possible_name in possible_names:
                    score = self._similarity(header, possible_name)
                    if score > best_match_score and score > 0.8:  # 相似度阈值
                        best_match_score = score
                        best_match_idx = idx
            
            if best_match_idx >= 0 and target_field not in field_column_map:
                field_column_map[target_field] = best_match_idx
        
        logger.info(f"字段映射结果: {field_column_map}")
        return field_column_map
    
    def _similarity(self, s1: str, s2: str) -> float:
        """计算两个字符串的相似度"""
        return SequenceMatcher(None, s1, s2).ratio()
    
    def _extract_product_from_row(
        self,
        row: tuple,
        headers: List[str],
        field_column_map: Dict[str, int],
        file_path: str,
        sheet_name: str,
        row_number: int
    ) -> Optional[Dict[str, Any]]:
        """从单行数据中提取产品信息"""
        product = {
            "source_file": file_path,
            "sheet_name": sheet_name,
            "row_number": row_number
        }
        
        for field, col_idx in field_column_map.items():
            if col_idx < len(row):
                value = row[col_idx]
                # 清理和格式化值
                if value is not None:
                    product[field] = str(value).strip()
                else:
                    product[field] = ""
        
        # 为缺失的字段填充默认值
        for field in self.FIELD_MAPPINGS.keys():
            if field not in product or not product[field]:
                product[field] = "待确认"
        
        return product if any(product.get(f) for f in field_column_map.keys()) else None

