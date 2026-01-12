#!/usr/bin/env python3
"""
创建巡店数据库并导入门店数据
"""

import json
import sqlite3
import random
from pathlib import Path

def create_database():
    """创建SQLite数据库和表结构"""
    db_path = Path(__file__).parent / "stores.db"
    
    # 如果数据库已存在，删除它
    if db_path.exists():
        db_path.unlink()
        print("已删除旧数据库")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 创建门店表
    cursor.execute('''
        CREATE TABLE stores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            adname TEXT,
            business_area TEXT,
            rating TEXT,
            address TEXT,
            location TEXT,
            store_level TEXT,
            revenue REAL,
            decoration_style TEXT
        )
    ''')
    
    conn.commit()
    print(f"✅ 数据库已创建: {db_path}")
    return conn


def load_stores_data():
    """从JSON文件加载门店数据"""
    json_path = Path(__file__).parent / "beijing_stores.json"
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data['stores']


def generate_mock_data():
    """生成mock数据"""
    # 门店等级：A/B/C/D
    store_levels = ['A', 'B', 'C', 'D']
    
    # 营收规模（单位：万元）
    # A级：2000-5000万，B级：1000-2000万，C级：500-1000万，D级：100-500万
    revenue_ranges = {
        'A': (2000, 5000),
        'B': (1000, 2000),
        'C': (500, 1000),
        'D': (100, 500)
    }
    
    # 装修风格
    decoration_styles = ['现代简约', '传统中式', '温馨家居', '时尚潮流']
    
    level = random.choice(store_levels)
    revenue_range = revenue_ranges[level]
    revenue = round(random.uniform(*revenue_range), 2)
    decoration = random.choice(decoration_styles)
    
    return level, revenue, decoration


def import_stores(conn, stores):
    """导入门店数据到数据库"""
    cursor = conn.cursor()
    
    for store in stores:
        # 提取需要的字段
        name = store.get('name', '')
        adname = store.get('adname', '')
        
        # business_area 可能是列表，需要转换
        business_area = store.get('business_area', '')
        if isinstance(business_area, list):
            business_area = ', '.join(business_area) if business_area else ''
        
        rating = store.get('rating', '')
        if isinstance(rating, list):
            rating = ', '.join(rating) if rating else ''
        
        address = store.get('address', '')
        location = store.get('location', '')
        
        # 生成mock数据
        store_level, revenue, decoration = generate_mock_data()
        
        # 插入数据
        cursor.execute('''
            INSERT INTO stores (name, adname, business_area, rating, address, location, 
                              store_level, revenue, decoration_style)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, adname, business_area, rating, address, location, 
              store_level, revenue, decoration))
    
    conn.commit()
    print(f"✅ 已导入 {len(stores)} 个门店数据")


def verify_data(conn):
    """验证导入的数据"""
    cursor = conn.cursor()
    
    # 统计总数
    cursor.execute("SELECT COUNT(*) FROM stores")
    total = cursor.fetchone()[0]
    print(f"\n数据库统计：")
    print(f"  总门店数: {total}")
    
    # 按等级统计
    cursor.execute("SELECT store_level, COUNT(*) FROM stores GROUP BY store_level")
    levels = cursor.fetchall()
    print(f"\n按等级分布：")
    for level, count in levels:
        print(f"  {level}级: {count}家")
    
    # 按装修风格统计
    cursor.execute("SELECT decoration_style, COUNT(*) FROM stores GROUP BY decoration_style")
    styles = cursor.fetchall()
    print(f"\n按装修风格分布：")
    for style, count in styles:
        print(f"  {style}: {count}家")
    
    # 显示前5条数据
    cursor.execute("SELECT name, adname, business_area, store_level, revenue, decoration_style FROM stores LIMIT 5")
    rows = cursor.fetchall()
    print(f"\n门店示例：")
    for row in rows:
        print(f"  {row[0]} | {row[1]} | {row[2]} | {row[3]}级 | {row[4]}万 | {row[5]}")


def main():
    """主函数"""
    print("="*60)
    print("创建巡店数据库")
    print("="*60)
    print()
    
    # 创建数据库
    conn = create_database()
    
    # 加载门店数据
    print("\n加载门店数据...")
    stores = load_stores_data()
    print(f"从JSON文件读取了 {len(stores)} 个门店")
    
    # 导入数据
    print("\n导入门店数据...")
    import_stores(conn, stores)
    
    # 验证数据
    verify_data(conn)
    
    conn.close()
    
    print("\n" + "="*60)
    print("数据库创建完成！")
    print("="*60)


if __name__ == "__main__":
    main()

