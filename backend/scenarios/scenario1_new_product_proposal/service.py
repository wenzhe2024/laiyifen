"""
场景1：新品提案报告编写
"""
import logging
import asyncio
import os
import uuid
import json
from typing import List, Dict, Any
from pathlib import Path
from datetime import datetime
from io import BytesIO
from openpyxl import load_workbook
from openai import OpenAI
from services import ai_manager
from config import get_config

from .excel_extractor import ExcelExtractor

logger = logging.getLogger(__name__)

# tmp文件夹路径
TMP_DIR = Path(__file__).parent / "tmp"


class FileStorage:
    """文件存储管理器 - 将文件保存到tmp文件夹"""
    
    def __init__(self):
        # 确保tmp目录存在
        TMP_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"文件存储目录: {TMP_DIR}")
    
    async def save_file(self, file_content: bytes, filename: str) -> str:
        """
        保存文件到tmp文件夹
        
        Args:
            file_content: 文件内容（字节）
            filename: 原始文件名
            
        Returns:
            文件ID
        """
        try:
            # 生成唯一文件ID
            file_id = str(uuid.uuid4())
            
            # 保留原始文件扩展名
            file_ext = Path(filename).suffix
            save_filename = f"{file_id}{file_ext}"
            save_path = TMP_DIR / save_filename
            
            # 保存文件
            with open(save_path, 'wb') as f:
                f.write(file_content)
            
            logger.info(f"文件已保存: {filename} -> {save_path} (size: {len(file_content)} bytes)")
            return file_id
            
        except Exception as e:
            logger.error(f"保存文件失败: {e}")
            raise Exception(f"保存文件失败: {str(e)}")
    
    def get_file_path(self, file_id: str) -> Path:
        """
        根据文件ID获取文件路径
        
        Args:
            file_id: 文件ID
            
        Returns:
            文件路径
        """
        # 查找匹配的文件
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
    
    def clear_tmp(self):
        """清空tmp文件夹"""
        try:
            for file_path in TMP_DIR.glob("*"):
                if file_path.is_file():
                    file_path.unlink()
            logger.info("tmp文件夹已清空")
        except Exception as e:
            logger.error(f"清空tmp文件夹失败: {e}")


class ProductExtractor:
    """产品信息提取器 - 从Excel文件提取产品信息"""
    
    @staticmethod
    def extract_from_excel(file_path: Path) -> List[Dict[str, Any]]:
        """
        从Excel文件中提取产品信息
        
        Args:
            file_path: Excel文件路径
            
        Returns:
            产品列表
        """
        try:
            wb = load_workbook(file_path)
            ws = wb.active
            
            # 获取表头（第2行是实际的字段名）
            headers = []
            for cell in ws[2]:
                headers.append(cell.value)
            
            # 创建字段索引映射
            field_map = {}
            for idx, header in enumerate(headers, 1):
                if header:
                    field_map[header] = idx
            
            # 提取产品数据
            products = []
            for row_idx in range(3, ws.max_row + 1):
                row = list(ws[row_idx])
                
                # 检查是否为空行
                if not any(cell.value for cell in row):
                    continue
                
                # 提取单个产品数据
                product = {}
                
                # 产品名称
                if '产品名称' in field_map:
                    col_idx = field_map['产品名称']
                    product['产品名称'] = row[col_idx - 1].value
                
                # 产品编号
                if '产品编码' in field_map:
                    col_idx = field_map['产品编码']
                    product['产品编号'] = row[col_idx - 1].value
                
                # 一品多商类型
                if '一品多商类型' in field_map:
                    col_idx = field_map['一品多商类型']
                    product['一品多商类型'] = row[col_idx - 1].value
                
                # 品类
                if 'MDM品类编码' in field_map:
                    col_idx = field_map['MDM品类编码']
                    product['品类'] = row[col_idx - 1].value
                
                # 原SAP分类
                if 'SAP分类编码' in field_map:
                    col_idx = field_map['SAP分类编码']
                    product['原SAP分类'] = row[col_idx - 1].value
                
                # SPU类型
                if 'SPU类型' in field_map:
                    col_idx = field_map['SPU类型']
                    product['SPU类型'] = row[col_idx - 1].value
                
                # 价格
                if '标准零售价' in field_map:
                    col_idx = field_map['标准零售价']
                    product['价格'] = row[col_idx - 1].value
                
                # 渠道
                if '销售场景' in field_map:
                    col_idx = field_map['销售场景']
                    sales_scenario = row[col_idx - 1].value
                    if sales_scenario:
                        product['渠道'] = [s.strip() for s in str(sales_scenario).split(',')]
                    else:
                        product['渠道'] = []
                
                # 如果产品编号存在，说明这是有效数据
                if product.get('产品编号'):
                    products.append(product)
            
            logger.info(f"从 {file_path.name} 提取了 {len(products)} 个产品")
            return products
            
        except Exception as e:
            logger.error(f"提取Excel失败: {e}")
            raise Exception(f"提取Excel失败: {str(e)}")


class ProductAnalyzer:
    """产品分析器 - 使用GPT进行多维度分析"""
    
    def __init__(self):
        """初始化分析器"""
        self.config = get_config()
        self.gpt_config = self.config.get('ai_services', {}).get('gpt', {})
        self.api_key = self.gpt_config.get('api_key')
        self.model = self.gpt_config.get('model', 'gpt-4o-mini')
        
        # 创建 OpenAI 客户端
        self.client = OpenAI(api_key=self.api_key)
    
    def analyze_products(self, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        对产品进行全维度分析（一次性调用GPT）
        
        Args:
            products: 产品列表
            
        Returns:
            分析结果
        """
        logger.info(f"开始分析 {len(products)} 个产品...")
        
        # 将产品信息转换为JSON格式
        products_json = json.dumps(products, ensure_ascii=False, indent=2)
        
        # 构建完整的prompt
        prompt = f"""请基于以下产品信息，进行全面的新品提案市场分析。

# 产品信息（JSON格式）
{products_json}

# 分析要求
请针对以上产品，从以下9个维度进行详细的市场分析：

1. 看行业 - 分析产品所在的行业现状，包括行业规模、增长趋势、技术发展、政策环境等
2. 看竞争 - 分析产品的竞争格局，包括主要竞争对手、市场份额、竞争优势和劣势、竞争策略等
3. 看客户 - 分析产品的客户群体特征，包括年龄、性别、收入水平、消费习惯、购买动机等
4. 看机会 - 分析产品的市场机会，包括市场空白点、未满足的需求、新兴趋势、潜在增长点等
5. 市场细分 - 对产品进行市场细分分析，从地理、人口、心理、行为等维度进行细分
6. 目标市场 - 确定产品的目标市场，分析目标市场的规模、增长潜力、可进入性
7. 定位 - 为产品制定核心定位策略，包括品牌定位、产品定位、价格定位
8. 应用场景 - 分析产品的应用场景，包括使用时机、使用地点、使用情境等具体场景
9. 目标用户 - 明确产品的目标用户画像，包括核心用户、次要用户、潜在用户的特征

# 输出要求
请以JSON格式输出分析结果，格式如下：
{{
  "看行业": "详细的行业分析内容...",
  "看竞争": "详细的竞争分析内容...",
  "看客户": "详细的客户分析内容...",
  "看机会": "详细的市场机会分析内容...",
  "市场细分": "详细的市场细分分析内容...",
  "目标市场": "详细的目标市场分析内容...",
  "定位": "详细的产品定位分析内容...",
  "应用场景": "详细的应用场景分析内容...",
  "目标用户": "详细的目标用户分析内容..."
}}

注意：
1. 每个维度的分析内容要详细、专业、有深度
2. 分析要结合产品的具体信息（名称、价格、品类等）
3. 输出必须是严格的JSON格式，可以直接被解析
4. 不要在JSON外添加任何额外的文字说明
5. 确保JSON格式正确，所有字符串都要用双引号"""

        system_prompt = "你是一位资深的市场分析专家，专注于食品行业的新品提案分析。请基于产品信息提供专业、深入、全面的市场分析，并严格按照要求的JSON格式输出。"
        
        logger.info("正在调用GPT进行全维度分析...")
        
        try:
            # 一次性调用GPT获取所有维度的分析
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7
            )
            
            analysis_result = response.choices[0].message.content
            
            # 解析GPT返回的JSON
            json_text = analysis_result.strip()
            
            # 如果包含markdown代码块标记，提取其中的JSON
            if json_text.startswith('```'):
                start_idx = json_text.find('\n') + 1
                end_idx = json_text.rfind('```')
                if end_idx > start_idx:
                    json_text = json_text[start_idx:end_idx].strip()
            
            # 解析JSON
            analysis_data = json.loads(json_text)
            
            logger.info("✅ 成功解析GPT返回的分析结果")
            
            return analysis_data
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}")
            raise Exception(f"分析结果解析失败: {str(e)}")
        except Exception as e:
            logger.error(f"GPT分析失败: {e}")
            raise Exception(f"分析失败: {str(e)}")


# 全局文件存储实例
file_storage = FileStorage()


class NewProductProposalService:
    """新品提案报告服务"""
    
    def __init__(self):
        self.ai_service = ai_manager.get_service('gpt')
        self.config = get_config()
        
        # 初始化Excel提取器
        self.excel_extractor = ExcelExtractor(ai_service=self.ai_service)
        
        # 初始化文件存储和分析器
        self.file_storage = file_storage
        self.product_extractor = ProductExtractor()
        self.product_analyzer = ProductAnalyzer()
    
    async def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """
        保存上传的文件到tmp文件夹
        
        Args:
            file_content: 文件内容
            filename: 文件名
            
        Returns:
            文件ID
        """
        return await self.file_storage.save_file(file_content, filename)
    
    async def analyze_from_file_ids(self, file_ids: List[str]) -> Dict[str, Any]:
        """
        从文件ID列表中读取文件并进行分析（简化版，使用GPT一次性分析）
        
        Args:
            file_ids: 文件ID列表
            
        Returns:
            分析报告
        """
        try:
            # Step 1: 从tmp文件夹读取文件并提取产品信息
            all_products = []
            
            for file_id in file_ids:
                file_path = self.file_storage.get_file_path(file_id)
                logger.info(f"开始处理文件: {file_path.name}")
                
                # 提取产品信息
                products = self.product_extractor.extract_from_excel(file_path)
                all_products.extend(products)
            
            if not all_products:
                raise Exception("未能从文件中提取到产品信息")
            
            logger.info(f"共提取 {len(all_products)} 个产品")
            
            # Step 2: 调用GPT进行分析
            analysis_result = self.product_analyzer.analyze_products(all_products)
            
            # Step 3: 构建最终结果
            result = {
                "状态": "成功",
                "产品数量": len(all_products),
                "产品列表": all_products,
                "分析结果": analysis_result
            }
            
            logger.info("分析报告生成完成")
            
            # 打印完整JSON到控制台
            print("\n" + "="*80)
            print("分析结果完整JSON:")
            print("="*80)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            print("="*80 + "\n")
            
            return result
            
        except Exception as e:
            logger.error(f"处理失败: {e}")
            raise

