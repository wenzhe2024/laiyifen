"""
生成门店评分数据到Excel
"""
import json
import random
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def load_beijing_stores():
    """从beijing_stores.json加载门店数据"""
    stores_file = Path(__file__).parent / "beijing_stores.json"
    with open(stores_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['stores']

def calculate_level(score):
    """根据总分计算门店等级"""
    if score >= 85:
        return "A"
    elif score >= 70:
        return "B"
    else:
        return "C"

def generate_store_metrics(store_name, location):
    """为每个门店生成评分指标"""
    
    # 根据区域和商圈调整基础分数
    base_score = random.randint(65, 95)
    
    # 6个维度的评分（会有一定的随机性和相关性）
    inspection_score = max(0, min(100, base_score + random.randint(-10, 10)))  # 巡检记录
    profit_score = max(0, min(100, base_score + random.randint(-15, 15)))      # 盈利状况
    rating_score = max(0, min(100, base_score + random.randint(-8, 12)))       # 店铺评分
    rent_score = max(0, min(100, base_score + random.randint(-20, 5)))         # 租金成本（越低越好，反向计分）
    operation_score = max(0, min(100, base_score + random.randint(-12, 8)))    # 运营效率
    location_score = max(0, min(100, base_score + random.randint(-10, 15)))    # 位置优势
    
    # 计算总分（加权平均）
    total_score = round(
        inspection_score * 0.2 +
        profit_score * 0.25 +
        rating_score * 0.15 +
        rent_score * 0.15 +
        operation_score * 0.15 +
        location_score * 0.1
    )
    
    level = calculate_level(total_score)
    
    return {
        "门店名称": store_name,
        "门店位置": location,
        "巡检记录得分": inspection_score,
        "盈利状况得分": profit_score,
        "店铺评分得分": rating_score,
        "租金成本得分": rent_score,
        "运营效率得分": operation_score,
        "位置优势得分": location_score,
        "综合得分": total_score,
        "门店等级": level
    }

def create_excel_with_style(data, output_file):
    """创建带样式的Excel文件"""
    wb = Workbook()
    ws = wb.active
    ws.title = "门店评分数据"
    
    # 定义样式
    header_font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='E60000', end_color='E60000', fill_type='solid')
    header_alignment = Alignment(horizontal='center', vertical='center')
    
    cell_font = Font(name='微软雅黑', size=10)
    cell_alignment = Alignment(horizontal='center', vertical='center')
    
    thin_border = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC')
    )
    
    # 写入标题行
    headers = list(data[0].keys())
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # 写入数据行
    for row_idx, row_data in enumerate(data, 2):
        for col_idx, header in enumerate(headers, 1):
            value = row_data[header]
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.font = cell_font
            cell.alignment = cell_alignment
            cell.border = thin_border
            
            # 根据等级设置不同的颜色
            if header == "门店等级":
                if value == "A":
                    cell.fill = PatternFill(start_color='D4EDDA', end_color='D4EDDA', fill_type='solid')
                elif value == "B":
                    cell.fill = PatternFill(start_color='FFF3CD', end_color='FFF3CD', fill_type='solid')
                elif value == "C":
                    cell.fill = PatternFill(start_color='F8D7DA', end_color='F8D7DA', fill_type='solid')
            
            # 根据分数设置颜色（综合得分）
            if header == "综合得分":
                if value >= 85:
                    cell.fill = PatternFill(start_color='D4EDDA', end_color='D4EDDA', fill_type='solid')
                elif value >= 70:
                    cell.fill = PatternFill(start_color='FFF3CD', end_color='FFF3CD', fill_type='solid')
                else:
                    cell.fill = PatternFill(start_color='F8D7DA', end_color='F8D7DA', fill_type='solid')
    
    # 调整列宽
    column_widths = {
        'A': 25,  # 门店名称
        'B': 30,  # 门店位置
        'C': 15,  # 巡检记录得分
        'D': 15,  # 盈利状况得分
        'E': 15,  # 店铺评分得分
        'F': 15,  # 租金成本得分
        'G': 15,  # 运营效率得分
        'H': 15,  # 位置优势得分
        'I': 12,  # 综合得分
        'J': 12   # 门店等级
    }
    
    for col, width in column_widths.items():
        ws.column_dimensions[col].width = width
    
    # 冻结首行
    ws.freeze_panes = 'A2'
    
    # 保存文件
    wb.save(output_file)
    print(f"Excel文件已生成: {output_file}")

def main():
    """主函数"""
    # 加载北京门店数据
    stores = load_beijing_stores()
    
    # 生成每个门店的评分数据
    store_data = []
    for store in stores:
        store_name = store.get('name', '未知门店')
        location = store.get('address', store.get('business_area', '未知位置'))
        
        metrics = generate_store_metrics(store_name, location)
        store_data.append(metrics)
    
    # 按综合得分降序排序
    store_data.sort(key=lambda x: x['综合得分'], reverse=True)
    
    # 生成Excel文件
    output_file = Path(__file__).parent / "store_evaluation_data.xlsx"
    create_excel_with_style(store_data, output_file)
    
    # 统计信息
    total_stores = len(store_data)
    a_level = sum(1 for s in store_data if s['门店等级'] == 'A')
    b_level = sum(1 for s in store_data if s['门店等级'] == 'B')
    c_level = sum(1 for s in store_data if s['门店等级'] == 'C')
    avg_score = sum(s['综合得分'] for s in store_data) / total_stores
    
    print(f"\n统计信息:")
    print(f"总门店数: {total_stores}")
    print(f"A级门店: {a_level} ({a_level/total_stores*100:.1f}%)")
    print(f"B级门店: {b_level} ({b_level/total_stores*100:.1f}%)")
    print(f"C级门店: {c_level} ({c_level/total_stores*100:.1f}%)")
    print(f"平均得分: {avg_score:.1f}")

if __name__ == "__main__":
    main()

