#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能文件信息提取工具

功能：
1. 支持PDF和Excel文件
2. 使用AI语义理解识别各种格式
3. 聚焦核心字段：产品配料表 + 工艺流程信息
4. 数据验证和清洗

使用方法：
    python extract_and_fill.py
"""

import os
import re
from typing import Dict, List, Tuple
import xlrd
import xlwt
from xlutils.copy import copy
import pdfplumber
import pandas as pd
from dotenv import load_dotenv
import json

# 加载环境变量
load_dotenv()


class AISemanticParser:
    """AI语义解析器 - 使用AI理解各种格式的投料表"""
    
    def __init__(self):
        self.ai_available = False
        self.use_openai = False
        
        # 检查OpenAI API
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=api_key)
                self.ai_available = True
                self.use_openai = True
                print("✓ OpenAI API已配置")
            except ImportError:
                print("⚠ openai包未安装")
        else:
            print("⚠ 未配置OPENAI_API_KEY，将使用规则解析")
    
    def parse_materials_with_ai(self, text: str) -> List[Dict]:
        """使用AI解析原材料信息（语义理解）"""
        if not self.ai_available:
            return self._parse_materials_with_rules(text)
        
        try:
            prompt = f"""
请从以下投料表文本中提取原材料信息。文本可能格式不规范，请根据语义理解提取。

需要提取的字段：
1. 原材料名称（必需）
2. 原材料类型（主料/辅料/添加剂等，如果没有明确说明，根据常识判断）
3. 投入量/用量（kg或其他单位）
4. 产地（如果有）
5. 品牌/供应商（如果有）
6. 规格（如25kg/包等，如果有）

文本内容：
{text}

请以JSON格式返回，格式如下：
[
  {{
    "名称": "小麦粉",
    "类型": "主料",
    "投入量": "1.31",
    "单位": "kg",
    "产地": "广东",
    "品牌": "",
    "规格": "25kg/包"
  }},
  ...
]

只返回JSON，不要其他说明文字。
"""
            
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "你是一个专业的食品配方数据提取专家。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # 提取JSON（可能被包裹在```json```中）
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            materials = json.loads(result_text)
            
            print(f"✓ AI成功解析 {len(materials)} 种原材料")
            return materials
            
        except Exception as e:
            print(f"⚠ AI解析失败，使用规则解析: {e}")
            return self._parse_materials_with_rules(text)
    
    def parse_process_with_ai(self, text: str) -> List[Dict]:
        """使用AI解析工艺流程信息"""
        if not self.ai_available:
            return self._parse_process_with_rules(text)
        
        try:
            prompt = f"""
请从以下文本中提取产品生产工艺流程信息。

需要提取的字段：
1. 工艺步骤名称（如：原料准备、混合、发酵、烘烤等）
2. 是否为关键控制点（是/否）
3. 关键控制点的参数（如温度、时间、压力等）

文本内容：
{text}

请以JSON格式返回，格式如下：
[
  {{
    "步骤": "原料混合",
    "是否关键点": "是",
    "控制参数": "温度25-30℃，时间15分钟"
  }},
  ...
]

只返回JSON，不要其他说明文字。如果文本中没有工艺流程信息，返回空数组[]。
"""
            
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "你是一个专业的食品工艺流程分析专家。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # 提取JSON
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            processes = json.loads(result_text)
            
            print(f"✓ AI成功解析 {len(processes)} 个工艺步骤")
            return processes
            
        except Exception as e:
            print(f"⚠ AI解析失败，使用规则解析: {e}")
            return self._parse_process_with_rules(text)
    
    def _parse_materials_with_rules(self, text: str) -> List[Dict]:
        """规则解析原材料（备用方案）"""
        materials = []
        lines = text.split('\n')
        
        # 常见的材料类型关键词
        main_material_keywords = ['主料', '原料', '基料']
        auxiliary_keywords = ['辅料', '配料', '添加剂']
        
        # 跳过的关键词（表头或无用信息）
        skip_keywords = [
            '原材料名称', '配料名称', '名称', '序号', '编号',
            '原料投入量', '原料投入成', '平均成品原', '料成本', '含水率',
            '原材料类型', '原料产地', '原料品牌', '原料等级', '原料采购',
            '价格单位', '重量单位', '产品生成量', '成品含水率', '得率',
            '合计', '注：', '备注'
        ]
        
        current_type = ""
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 2:
                continue
            
            # 跳过表头和无用行
            if any(kw in line for kw in skip_keywords):
                continue
            
            # 更新当前类型
            if any(kw in line for kw in main_material_keywords):
                current_type = "主料"
                # 如果这行只有类型标识，继续下一行
                if line in main_material_keywords:
                    continue
            elif any(kw in line for kw in auxiliary_keywords):
                current_type = "辅料"
                if line in auxiliary_keywords:
                    continue
            
            # 提取材料名称（2-6个中文字符）
            name_matches = re.findall(r'([\u4e00-\u9fa5]{2,6})', line)
            if not name_matches:
                continue
            
            # 选择最可能的名称（第一个合理的中文词组）
            name = ""
            for match in name_matches:
                # 排除一些明显的非材料名词
                if match not in ['主料', '辅料', '产地', '品牌', '规格', '价格', '投入量', '成本']:
                    name = match
                    break
            
            if not name:
                continue
            
            # 提取数字（投入量）
            numbers = re.findall(r'(\d+\.?\d*)', line)
            # 过滤掉太大或太小的数字（可能是价格或其他）
            valid_numbers = [n for n in numbers if 0.001 < float(n) < 1000]
            quantity = valid_numbers[0] if valid_numbers else ""
            
            # 提取产地（常见的地名）
            origin_patterns = [
                r'(广东|山东|河南|四川|湖南|湖北|江苏|浙江|福建|江西|广西|云南|贵州|河北|山西|陕西|甘肃|青海|台湾|北京|上海|天津|重庆)',
                r'(新西兰|澳大利亚|美国|加拿大|法国|德国|日本|韩国|泰国|越南|印度|巴西)'
            ]
            origin = ""
            for pattern in origin_patterns:
                match = re.search(pattern, line)
                if match:
                    origin = match.group(1)
                    break
            
            # 提取品牌（2-6个连续中文或英文）
            brand_match = re.search(r'([A-Za-z\u4e00-\u9fa5]{2,8}(?:品牌|食品|乳业|集团)?)', line)
            brand = brand_match.group(1) if brand_match and brand_match.group(1) != name else ""
            
            # 提取规格
            spec_match = re.search(r'(\d+[kKgGmMlL]{1,2}[/／][包袋件箱桶瓶盒罐])', line)
            spec = spec_match.group(1) if spec_match else ""
            
            # 只添加有名称和投入量的材料
            if name and quantity:
                # 检查是否重复
                is_duplicate = False
                for existing in materials:
                    if existing['名称'] == name and existing['投入量'] == quantity:
                        is_duplicate = True
                        break
                
                if not is_duplicate:
                    materials.append({
                        '名称': name,
                        '类型': current_type or '未分类',
                        '投入量': quantity,
                        '单位': 'kg',
                        '产地': origin,
                        '品牌': brand,
                        '规格': spec
                    })
        
        return materials
    
    def _parse_process_with_rules(self, text: str) -> List[Dict]:
        """规则解析工艺流程（备用方案）"""
        processes = []
        
        # 常见工艺步骤关键词
        process_keywords = [
            '混合', '搅拌', '发酵', '烘烤', '冷却', '包装',
            '清洗', '切割', '加热', '冷藏', '熟化', '成型'
        ]
        
        lines = text.split('\n')
        for line in lines:
            for keyword in process_keywords:
                if keyword in line:
                    processes.append({
                        '步骤': keyword,
                        '是否关键点': '否',
                        '控制参数': ''
                    })
                    break
        
        return processes


class SmartFileParser:
    """智能文件解析器 - 支持PDF和Excel文件"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.file_type = self._detect_file_type()
        self.ai_parser = AISemanticParser()
        self.materials = []
        self.processes = []
    
    def _detect_file_type(self) -> str:
        """检测文件类型"""
        ext = os.path.splitext(self.file_path)[1].lower()
        if ext == '.pdf':
            return 'pdf'
        elif ext in ['.xls', '.xlsx']:
            return 'excel'
        else:
            return 'unknown'
    
    def parse(self) -> Tuple[List[Dict], List[Dict]]:
        """执行完整解析流程"""
        if self.file_type == 'pdf':
            return self._parse_pdf()
        elif self.file_type == 'excel':
            return self._parse_excel()
        else:
            print(f"✗ 不支持的文件类型: {self.file_path}")
            return [], []
    
    def _parse_pdf(self) -> Tuple[List[Dict], List[Dict]]:
        """解析PDF文件"""
        print(f"  [PDF] {os.path.basename(self.file_path)}")
        
        # 方法1: 尝试结构化表格提取
        materials_from_table, processes_from_table = self._extract_materials_from_pdf_table()
        
        if materials_from_table:
            # 如果表格提取成功，直接返回
            print(f"    ✓ 从表格提取 {len(materials_from_table)} 种原材料")
            return materials_from_table, processes_from_table
        
        # 方法2: 回退到文本提取 + AI/规则解析
        text_from_table = self._extract_from_pdf_table()
        text_from_pdf = self._extract_pdf_text()
        combined_text = text_from_table + "\n" + text_from_pdf
        
        if not combined_text.strip():
            print("    ✗ 无法提取文本")
            return [], []
        
        print(f"    ✓ 提取 {len(combined_text)} 个字符")
        
        # 使用AI解析
        materials = self.ai_parser.parse_materials_with_ai(combined_text)
        processes = self.ai_parser.parse_process_with_ai(combined_text)
        
        return materials, processes
    
    def _extract_materials_from_pdf_table(self) -> Tuple[List[Dict], List[Dict]]:
        """从PDF表格结构化提取材料信息"""
        try:
            with pdfplumber.open(self.file_path) as pdf:
                for page in pdf.pages:
                    tables = page.extract_tables()
                    if not tables:
                        continue
                    
                    for table in tables:
                        if len(table) < 2:
                            continue
                        
                        # 分析表头
                        header = table[0]
                        
                        # 查找关键列的索引
                        name_col = None
                        type_col = None
                        origin_col = None
                        brand_col = None
                        spec_col = None
                        qty_col = None
                        ratio_col = None
                        
                        for i, h in enumerate(header):
                            h_str = str(h).lower() if h else ''
                            if '名称' in h_str and not name_col:
                                name_col = i
                            elif '类型' in h_str:
                                type_col = i
                            elif '产地' in h_str:
                                origin_col = i
                            elif '品牌' in h_str:
                                brand_col = i
                            elif '规格' in h_str or '等级' in h_str:
                                spec_col = i
                            elif '投入量' in h_str and 'kg' in h_str:
                                qty_col = i
                            elif '%' in h_str or '占比' in h_str or '含水率' in h_str:
                                # 含水率列可能是配方占比
                                ratio_col = i
                        
                        # 如果找到了名称列，尝试提取数据
                        if name_col is not None:
                            materials = []
                            
                            for row in table[1:]:  # 跳过表头
                                if len(row) <= name_col:
                                    continue
                                
                                name = str(row[name_col]).strip() if row[name_col] else ''
                                
                                # 跳过无效行
                                if not name or name in ['', '合计', '小计']:
                                    continue
                                
                                material = {'名称': name}
                                
                                # 提取类型
                                if type_col is not None and len(row) > type_col:
                                    mat_type = str(row[type_col]).strip() if row[type_col] else ''
                                    if mat_type:
                                        material['类型'] = mat_type
                                
                                # 提取产地
                                if origin_col is not None and len(row) > origin_col:
                                    origin = str(row[origin_col]).strip() if row[origin_col] else ''
                                    if origin:
                                        material['产地'] = origin
                                
                                # 提取品牌
                                if brand_col is not None and len(row) > brand_col:
                                    brand = str(row[brand_col]).strip() if row[brand_col] else ''
                                    if brand:
                                        material['品牌'] = brand
                                
                                # 提取规格
                                if spec_col is not None and len(row) > spec_col:
                                    spec = str(row[spec_col]).strip() if row[spec_col] else ''
                                    if spec:
                                        material['规格'] = spec
                                
                                # 提取投入量
                                if qty_col is not None and len(row) > qty_col:
                                    qty = str(row[qty_col]).strip() if row[qty_col] else ''
                                    if qty:
                                        material['投入量'] = qty
                                
                                # 提取配方占比（从含水率列或占比列）
                                if ratio_col is not None and len(row) > ratio_col:
                                    ratio = str(row[ratio_col]).strip() if row[ratio_col] else ''
                                    if ratio and '%' in ratio:
                                        # 去除%符号并验证是否为有效数字
                                        ratio_num = ratio.replace('%', '').strip()
                                        try:
                                            ratio_val = float(ratio_num)
                                            if 0 < ratio_val <= 100:
                                                material['配方占比'] = ratio_num
                                        except:
                                            pass
                                
                                materials.append(material)
                            
                            if materials:
                                return materials, []
            
            return [], []
            
        except Exception as e:
            return [], []
    
    def _parse_excel(self) -> Tuple[List[Dict], List[Dict]]:
        """解析Excel文件 - 改进版，识别表格结构"""
        print(f"  [Excel] {os.path.basename(self.file_path)}")
        
        try:
            # 读取Excel文件的所有工作表
            df_dict = pd.read_excel(self.file_path, sheet_name=None)
            
            all_materials = []
            all_processes = []
            
            # 遍历所有工作表
            for sheet_name, sheet_df in df_dict.items():
                print(f"    读取工作表: {sheet_name}")
                
                # 查找原料信息（通过列名匹配）
                material_found = False
                for col in sheet_df.columns:
                    col_str = str(col)
                    # 识别原料名称列
                    if '原料' in col_str or '产品名称' in col_str or '名称' in col_str:
                        for idx, row in sheet_df.iterrows():
                            material_name = row.get(col, None)
                            if pd.notna(material_name) and str(material_name).strip():
                                name = str(material_name).strip()
                                # 过滤标题行和无效行
                                if name not in ['关键原料', '产品名称', '原料', 'NaN', '']:
                                    material_info = {'名称': name}
                                    
                                    # 查找供应商信息
                                    for supplier_col in sheet_df.columns:
                                        if '供应商' in str(supplier_col):
                                            supplier = row.get(supplier_col, None)
                                            if pd.notna(supplier):
                                                material_info['供应商'] = str(supplier).strip()
                                    
                                    # 查找投入量/投料占比
                                    for qty_col in sheet_df.columns:
                                        if '投料' in str(qty_col) or '占比' in str(qty_col) or '投入' in str(qty_col):
                                            qty = row.get(qty_col, None)
                                            if pd.notna(qty):
                                                material_info['投入量'] = str(qty).strip()
                                    
                                    all_materials.append(material_info)
                                    material_found = True
                
                # 如果按表格结构没找到，使用AI解析整个表格文本
                if not material_found:
                    # 将DataFrame转换为文本
                    all_text = []
                    for _, row in sheet_df.iterrows():
                        row_text = " | ".join([str(cell) for cell in row if pd.notna(cell)])
                        if row_text.strip():
                            all_text.append(row_text)
                    
                    combined_text = "\n".join(all_text)
                    
                    if combined_text.strip():
                        # 使用AI解析
                        materials = self.ai_parser.parse_materials_with_ai(combined_text)
                        processes = self.ai_parser.parse_process_with_ai(combined_text)
                        all_materials.extend(materials)
                        all_processes.extend(processes)
            
            if not all_materials and not all_processes:
                print("    ✗ 未提取到有效信息")
                return [], []
            
            print(f"    ✓ 提取到 {len(all_materials)} 种原材料, {len(all_processes)} 个工艺步骤")
            
            return all_materials, all_processes
            
        except Exception as e:
            print(f"    ✗ Excel解析失败: {e}")
            import traceback
            traceback.print_exc()
            return [], []
    
    def _extract_from_pdf_table(self) -> str:
        """从PDF表格提取"""
        try:
            with pdfplumber.open(self.file_path) as pdf:
                all_text = []
                for page in pdf.pages:
                    tables = page.extract_tables()
                    for table in tables:
                        for row in table:
                            all_text.append(" | ".join([str(cell) for cell in row if cell]))
                return "\n".join(all_text)
        except Exception as e:
            return ""
    
    def _extract_pdf_text(self) -> str:
        """从PDF提取普通文本"""
        try:
            with pdfplumber.open(self.file_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            return ""


class EnhancedExcelFiller:
    """增强版Excel填充器 - 聚焦核心字段"""
    
    def __init__(self, excel_path: str, sheet_name: str = None):
        self.excel_path = excel_path
        self.workbook = xlrd.open_workbook(excel_path, formatting_info=True)
        
        # 自动选择非空的工作表
        if sheet_name is None:
            for i in range(self.workbook.nsheets):
                test_sheet = self.workbook.sheet_by_index(i)
                if test_sheet.nrows > 0:
                    sheet_name = test_sheet.name
                    break
            if sheet_name is None:
                raise ValueError("Excel文件中没有找到非空工作表")
        
        self.sheet_name = sheet_name
        self.sheet = self.workbook.sheet_by_name(sheet_name)
        self.write_workbook = copy(self.workbook)
        sheet_index = self.workbook.sheet_names().index(sheet_name)
        self.write_sheet = self.write_workbook.get_sheet(sheet_index)
        self.default_style = xlwt.XFStyle()
    
    def validate_material_name(self, name: str) -> bool:
        """
        验证配料名称是否有效
        
        无效情况：
        - 纯数字
        - 长度小于2
        - 包含过多数字
        - 常见的无效词汇
        """
        if not name or not isinstance(name, str):
            return False
        
        name = name.strip()
        
        # 长度检查
        if len(name) < 2:
            return False
        
        # 纯数字检查
        if name.replace('.', '').replace(',', '').isdigit():
            return False
        
        # 数字占比过高（超过50%）
        digit_count = sum(c.isdigit() for c in name)
        if len(name) > 0 and digit_count / len(name) > 0.5:
            return False
        
        # 无效词汇检查
        invalid_keywords = [
            '合计', '小计', '总计', '备注', '注：', '说明',
            '序号', '编号', 'kg', 'g', '%', '元', '价格',
            '周转箱', '编织袋', '包装', '箱装', '袋装',
            '工艺', '流程', '步骤', '操作',
            '/', '|',
        ]
        if any(keyword in name for keyword in invalid_keywords):
            return False
        
        # 过滤产品名称（通常包含"蒸"、"煮"等加工动词）
        # 但要允许原料名称中合理的字（比如"蒸汽"）
        if name.startswith('蒸') or name.startswith('煮') or name.startswith('炒'):
            return False
        
        # 过滤公司名称
        if '有限公司' in name or name.endswith('公司'):
            return False
        
        return True
    
    def validate_material(self, material: Dict) -> Tuple[bool, str]:
        """
        验证单个材料数据的完整性和有效性
        
        返回: (是否有效, 错误信息)
        """
        name = material.get('名称', '')
        
        # 检查名称
        if not self.validate_material_name(name):
            return False, f"无效的配料名称: '{name}'"
        
        # 检查投入量
        try:
            quantity = material.get('投入量', '0')
            weight = float(quantity) if quantity else 0
            if weight <= 0 or weight > 10000:  # 合理范围检查
                return False, f"投入量异常: {weight}kg"
        except:
            return False, f"投入量格式错误: {material.get('投入量')}"
        
        return True, ""
    
    def fill_materials(self, materials: List[Dict], start_row: int = 16):
        """填充产品配料表"""
        print("\n填充产品配料表：")
        print("=" * 60)
        
        # === 第一步：数据验证和清洗 ===
        print("\n[数据验证] 检查材料数据质量...")
        valid_materials = []
        invalid_count = 0
        
        for material in materials:
            is_valid, error_msg = self.validate_material(material)
            if is_valid:
                valid_materials.append(material)
            else:
                invalid_count += 1
                print(f"  ⚠ 跳过无效数据: {error_msg}")
        
        print(f"✓ 验证完成: {len(valid_materials)} 个有效材料，{invalid_count} 个无效数据已过滤")
        
        if not valid_materials:
            print("\n✗ 错误: 没有有效的材料数据可填充")
            return
        
        # === 第二步：填充数据 ===
        # 列位置
        col_name = 3      # 配料名称
        col_ratio = 4     # 配方占比
        col_supplier = 6  # 供应商
        
        filled_count = 0
        for i, material in enumerate(valid_materials):
            if i >= 11:  # 模板限制
                print(f"\n⚠ 材料数量超过11个，后续材料未填充")
                break
            
            row = start_row + i
            
            # 1. 填充名称（再次验证）
            name = material.get('名称', '')
            if not self.validate_material_name(name):
                print(f"\n[{i+1}] 跳过: 名称验证失败 '{name}'")
                continue
            
            self.write_sheet.write(row, col_name, name, self.default_style)
            print(f"\n[{i+1}] {name}")
            filled_count += 1
            
            # 2. 填充配方占比（仅使用原始数据中的占比，不计算）
            ratio_value = material.get('配方占比', '') or material.get('占比', '')
            if ratio_value and str(ratio_value).strip():
                # 清理占比值（去除%符号等）
                ratio_str = str(ratio_value).strip().replace('%', '').replace('％', '')
                try:
                    # 验证是否为有效数字
                    ratio_num = float(ratio_str)
                    if 0 < ratio_num <= 100:
                        self.write_sheet.write(row, col_ratio, ratio_str, self.default_style)
                        print(f"    配方占比: {ratio_str}%")
                    else:
                        print(f"    ⚠ 配方占比超出范围(0-100): {ratio_str}")
                except:
                    print(f"    ⚠ 配方占比格式无效: {ratio_value}")
            
            # 显示投入量（如果有）
            qty = material.get('投入量', '')
            if qty and str(qty).strip():
                print(f"    投入量: {qty}")
            # 显示投入量（如果有）
            qty = material.get('投入量', '')
            if qty and str(qty).strip():
                print(f"    投入量: {qty}")
            
            # 3. 填充供应商信息
            supplier = material.get('供应商', '') or material.get('原料供应商', '')
            origin = material.get('产地', '')
            brand = material.get('品牌', '')
            
            # 优先使用供应商字段
            if supplier and str(supplier).strip():
                supplier_str = str(supplier).strip()
            else:
                # 组合产地和品牌
                parts = []
                if origin and str(origin).strip():
                    origin_str = str(origin).strip()
                    # 去除类型标识
                    if origin_str not in ['主料', '辅料']:
                        parts.append(origin_str)
                
                if brand and str(brand).strip():
                    brand_str = str(brand).strip()
                    # 去除类型标识
                    if brand_str not in ['主料', '辅料']:
                        parts.append(brand_str)
                
                supplier_str = ' '.join(parts) if parts else ''
            
            if supplier_str:
                self.write_sheet.write(row, col_supplier, supplier_str, self.default_style)
                print(f"    供应商: {supplier_str}")
            
            # 显示其他信息
            if material.get('规格'):
                print(f"    规格: {material.get('规格')}")
        
        print(f"\n✓ 成功填充 {filled_count} 种原材料")
    
    def fill_processes(self, processes: List[Dict], start_row: int = 32):
        """填充产品主要工艺流程信息"""
        print("\n\n填充工艺流程信息：")
        print("=" * 60)
        
        if not processes:
            print("未提取到工艺流程信息")
            return
        
        # 列位置
        col_step = 2      # 主要工艺流程步骤（第3列）
        col_critical = 5  # 是否关键控制点（第6列）
        col_params = 6    # 关键控制点限值描述（第7列）
        
        for i, process in enumerate(processes):
            if i >= 12:  # 模板限制
                print(f"\n⚠ 工艺步骤超过12个，后续步骤未填充")
                break
            
            row = start_row + i
            
            # 1. 填充步骤名称
            step = process.get('步骤', '')
            if step:
                self.write_sheet.write(row, col_step, step, self.default_style)
                print(f"\n[{i+1}] {step}")
            
            # 2. 填充是否关键点
            is_critical = process.get('是否关键点', '否')
            self.write_sheet.write(row, col_critical, is_critical, self.default_style)
            print(f"    关键控制点: {is_critical}")
            
            # 3. 填充控制参数
            params = process.get('控制参数', '')
            if params:
                self.write_sheet.write(row, col_params, params, self.default_style)
                print(f"    控制参数: {params}")
    
    def save(self, output_path: str):
        """保存文件"""
        try:
            self.write_workbook.save(output_path)
            print(f"\n✓ Excel文件已保存: {output_path}")
            return True
        except Exception as e:
            print(f"\n✗ 保存失败: {e}")
            return False


def batch_process_files(input_files: List[str], excel_template: str, output_path: str = None) -> bool:
    """
    批量处理多个文件（支持PDF和Excel），合并信息后填充到Excel模板
    
    Args:
        input_files: 输入文件路径列表（可以是PDF或Excel）
        excel_template: Excel模板文件路径
        output_path: 输出文件路径（可选，默认为模板文件名_已填充.xls）
    
    Returns:
        bool: 处理是否成功
    
    示例:
        input_files = ["产品A投料表.pdf", "产品B信息.xlsx", "产品C投料表.pdf"]
        excel_template = "产品信息登记表.xls"
        batch_process_files(input_files, excel_template)
    """
    print("=" * 80)
    print(" " * 25 + "批量处理文件")
    print("=" * 80)
    print(f"\n待处理文件数量: {len(input_files)}")
    
    # 分类文件
    pdf_count = sum(1 for f in input_files if f.lower().endswith('.pdf'))
    excel_count = sum(1 for f in input_files if f.lower().endswith(('.xls', '.xlsx')))
    
    print(f"  - PDF文件: {pdf_count} 个")
    print(f"  - Excel文件: {excel_count} 个")
    print(f"\nExcel模板: {excel_template}")
    
    # 如果未指定输出路径，自动生成
    if output_path is None:
        base_name = excel_template.rsplit('.', 1)[0]
        output_path = f"{base_name}_已填充.xls"
    
    # 收集所有文件的材料和工艺信息
    all_materials = []
    all_processes = []
    
    print("\n" + "=" * 80)
    print("【步骤 1】解析所有文件")
    print("=" * 80)
    
    for i, file_path in enumerate(input_files, 1):
        print(f"\n--- 处理第 {i}/{len(input_files)} 个文件 ---")
        
        try:
            # 检查文件是否存在
            if not os.path.exists(file_path):
                print(f"  ✗ 文件不存在: {file_path}")
                continue
            
            # 使用智能文件解析器
            parser = SmartFileParser(file_path)
            materials, processes = parser.parse()
            
            if materials:
                print(f"    ✓ 提取到 {len(materials)} 种原材料")
                all_materials.extend(materials)
            else:
                print(f"    ⚠ 未提取到原材料信息")
            
            if processes:
                print(f"    ✓ 提取到 {len(processes)} 个工艺步骤")
                all_processes.extend(processes)
            else:
                print(f"    ⚠ 未提取到工艺流程信息")
                
        except Exception as e:
            print(f"  ✗ 处理失败: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # 汇总统计
    print("\n" + "=" * 80)
    print("【汇总统计】")
    print("=" * 80)
    print(f"总共提取: {len(all_materials)} 种原材料")
    print(f"总共提取: {len(all_processes)} 个工艺步骤")
    
    if not all_materials:
        print("\n✗ 错误: 未能从任何文件中提取到原材料信息")
        return False
    
    # 去重处理（基于名称和投入量）
    print("\n[数据去重] 合并相同的材料...")
    unique_materials = []
    seen = set()
    
    for material in all_materials:
        key = (material.get('名称', ''), material.get('投入量', ''))
        if key not in seen:
            seen.add(key)
            unique_materials.append(material)
    
    removed_count = len(all_materials) - len(unique_materials)
    if removed_count > 0:
        print(f"  移除 {removed_count} 个重复材料")
    print(f"  保留 {len(unique_materials)} 个唯一材料")
    
    # 工艺流程去重
    unique_processes = []
    seen_steps = set()
    
    for process in all_processes:
        step = process.get('步骤', '')
        if step and step not in seen_steps:
            seen_steps.add(step)
            unique_processes.append(process)
    
    # 填充Excel
    print("\n" + "=" * 80)
    print("【步骤 2】填充Excel表格")
    print("=" * 80)
    
    try:
        filler = EnhancedExcelFiller(excel_template)
        filler.fill_materials(unique_materials)
        filler.fill_processes(unique_processes)
        
    except FileNotFoundError:
        print(f"\n✗ 找不到Excel模板: {excel_template}")
        return False
    except Exception as e:
        print(f"\n✗ Excel填充失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 保存结果
    print("\n" + "=" * 80)
    print("【步骤 3】保存结果")
    print("=" * 80)
    
    success = filler.save(output_path)
    
    if success:
        print("\n" + "=" * 80)
        print(" " * 30 + "✓ 批量处理完成！")
        print("=" * 80)
        print(f"\n输出文件: {output_path}")
        print(f"\n统计信息:")
        print(f"  - 处理文件数: {len(input_files)} 个")
        print(f"  - PDF文件: {pdf_count} 个")
        print(f"  - Excel文件: {excel_count} 个")
        print(f"  - 填充原材料: {len(unique_materials)} 种")
        print(f"  - 填充工艺步骤: {len(unique_processes)} 个")
        return True
    else:
        print("\n" + "=" * 80)
        print(" " * 30 + "✗ 处理失败")
        print("=" * 80)
        return False


def main():
    """主函数 - 单个文件处理"""
    
    # 文件路径
    pdf_path = "嫩吐司投料表7.29(1).pdf"
    excel_path = "嫩吐司 新品引进产品信息登记表7.29.xls"
    output_path = "嫩吐司 新品引进产品信息登记表_已填充.xls"
    
    print("=" * 80)
    print(" " * 20 + "智能文件信息提取工具")
    print(" " * 25 + "（支持PDF和Excel）")
    print("=" * 80)
    
    # 1. 解析文件
    print("\n【步骤 1/3】解析文件")
    print("-" * 80)
    
    try:
        parser = SmartFileParser(pdf_path)
        materials, processes = parser.parse()
        
        if not materials:
            print("\n✗ 未能提取到原材料信息")
            print("提示：")
            print("1. 检查文件格式是否正确")
            print("2. 如果想使用AI语义识别，请配置OPENAI_API_KEY环境变量")
            return
        
        print(f"\n✓ 成功提取 {len(materials)} 种原材料")
        print(f"✓ 成功提取 {len(processes)} 个工艺步骤")
        
    except FileNotFoundError:
        print(f"\n✗ 找不到文件: {pdf_path}")
        return
    except Exception as e:
        print(f"\n✗ 文件解析失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 2. 填充Excel
    print("\n\n【步骤 2/3】填充Excel表格")
    print("-" * 80)
    
    try:
        filler = EnhancedExcelFiller(excel_path)
        filler.fill_materials(materials)
        filler.fill_processes(processes)
        
    except FileNotFoundError:
        print(f"\n✗ 找不到Excel文件: {excel_path}")
        return
    except Exception as e:
        print(f"\n✗ Excel填充失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 3. 保存
    print("\n\n【步骤 3/3】保存结果")
    print("-" * 80)
    
    success = filler.save(output_path)
    
    if success:
        print("\n" + "=" * 80)
        print(" " * 30 + "✓ 处理完成！")
        print("=" * 80)
        print(f"\n输出文件: {output_path}")
        print("\n提示：")
        print("- 已填充产品配料表（第17-27行）")
        print("- 已填充工艺流程信息（第33-44行）")
    else:
        print("\n" + "=" * 80)
        print(" " * 30 + "✗ 处理失败")
        print("=" * 80)


if __name__ == "__main__":
    main()

