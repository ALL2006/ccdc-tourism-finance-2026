#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
文旅财报智能体 - 模拟数据初始化脚本
为8家文旅公司创建模拟财务数据和ESG数据
"""

import sqlite3
import random
from pathlib import Path
from datetime import datetime

# 数据库路径
DB_PATH = Path(__file__).parent.parent / "data" / "database" / "tourism_finance.db"

# 8家文旅公司
COMPANIES = [
    {'stock_code': '600054', 'name': '黄山旅游', 'type': '景点旅游'},
    {'stock_code': '000888', 'name': '峨眉山A', 'type': '景点旅游'},
    {'stock_code': '002059', 'name': '云南旅游', 'type': '景点旅游'},
    {'stock_code': '600138', 'name': '中青旅', 'type': '旅行社'},
    {'stock_code': '601888', 'name': '中国中免', 'type': '旅行社'},
    {'stock_code': '300144', 'name': '宋城演艺', 'type': '文化娱乐'},
    {'stock_code': '000069', 'name': '华侨城A', 'type': '文化娱乐'},
    {'stock_code': '600754', 'name': '锦江酒店', 'type': '酒店餐饮'},
]

def init_database():
    """初始化数据库表"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 读取并执行SQL脚本
    sql_path = Path(__file__).parent / "init_tables.sql"
    if sql_path.exists():
        with open(sql_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
            cursor.executescript(sql_script)
        print("[OK] 数据库表创建成功")
    else:
        print("[ERROR] SQL脚本文件不存在")

    conn.commit()
    conn.close()

def seed_companies():
    """填充公司基本信息"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for company in COMPANIES:
        code = company['stock_code']
        # 检查是否已存在
        cursor.execute("SELECT * FROM companies WHERE stock_code = ?", (code,))
        if cursor.fetchone():
            continue

        cursor.execute("""
            INSERT OR REPLACE INTO companies (stock_code, company_name, company_type, industry, listed_date)
            VALUES (?, ?, ?, ?, ?)
        """, (code, company['name'], company['type'], '文化旅游', '2010-01-01'))

    conn.commit()
    print(f"[OK] 公司信息填充完成 ({len(COMPANIES)}家)")
    conn.close()

def seed_financial_data():
    """填充模拟财务数据"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for company in COMPANIES:
        code = company['stock_code']

        # 根据公司类型生成不同范围的财务数据
        base_revenue = {
            '景点旅游': 500_000_000,
            '旅行社': 10_000_000_000,
            '文化娱乐': 3_000_000_000,
            '酒店餐饮': 15_000_000_000,
        }.get(company['type'], 1_000_000_000)

        for year in [2022, 2023, 2024]:
            for quarter in ['03-31', '06-30', '09-30', '12-31']:
                report_date = f"{year}-{quarter}"

                # 生成带有随机波动的数据
                revenue = base_revenue * (1 + random.uniform(-0.3, 0.5))
                net_profit = revenue * random.uniform(0.05, 0.15)
                total_assets = revenue * random.uniform(1.5, 3)
                total_liabilities = total_assets * random.uniform(0.3, 0.7)
                owner_equities = total_assets - total_liabilities

                # 填充 financial_data 表
                cursor.execute("""
                    INSERT OR REPLACE INTO financial_data
                    (stock_code, report_date, report_type, revenue, net_profit, total_assets,
                     total_liabilities, owner_equities, roe, roa, debt_to_asset_ratio, current_ratio)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    code, report_date, 'Q',
                    round(revenue, 2),
                    round(net_profit, 2),
                    round(total_assets, 2),
                    round(total_liabilities, 2),
                    round(owner_equities, 2),
                    round(net_profit / owner_equities * 100, 2) if owner_equities > 0 else 0,
                    round(net_profit / total_assets * 100, 2) if total_assets > 0 else 0,
                    round(total_liabilities / total_assets * 100, 2) if total_assets > 0 else 0,
                    round(random.uniform(1.0, 2.5), 2)
                ))

    conn.commit()
    print("[OK] 财务数据填充完成")
    conn.close()

def seed_esg_data():
    """填充ESG数据"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for company in COMPANIES:
        code = company['stock_code']

        for year in [2022, 2023, 2024]:
            # 生成ESG评分
            e_score = round(random.uniform(20, 35), 1)
            s_score = round(random.uniform(20, 35), 1)
            g_score = round(random.uniform(18, 30), 1)
            esg_score = e_score + s_score + g_score

            # 计算等级
            if esg_score >= 80:
                rating, level = 'AAA', '优秀'
            elif esg_score >= 60:
                rating, level = 'AA', '良好'
            elif esg_score >= 40:
                rating, level = 'BBB', '一般'
            else:
                rating, level = 'BB', '待改进'

            cursor.execute("""
                INSERT OR REPLACE INTO esg_data
                (stock_code, year, report_date, e_score, s_score, g_score, esg_score,
                 esg_rating, esg_level, industry_percentile,
                 employee_count, independent_directors, board_size)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                code, year, f"{year}-12-31",
                e_score, s_score, g_score, round(esg_score, 1),
                rating, level, round(random.uniform(30, 80), 1),
                random.randint(500, 5000),
                random.randint(3, 6),
                random.randint(9, 15)
            ))

    conn.commit()
    print("[OK] ESG数据填充完成")
    conn.close()

def seed_stock_prices():
    """填充股价数据"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for company in COMPANIES:
        code = company['stock_code']

        # 生成最近30天的股价数据
        base_price = random.uniform(8, 50)
        for i in range(30):
            date = datetime.now().date()
            trade_date = f"{date.year}-{date.month:02d}-{date.day:02d}"

            change_pct = random.uniform(-0.05, 0.05)
            open_price = base_price * (1 + random.uniform(-0.02, 0.02))
            close_price = open_price * (1 + change_pct)
            high_price = max(open_price, close_price) * (1 + random.uniform(0, 0.02))
            low_price = min(open_price, close_price) * (1 - random.uniform(0, 0.02))

            cursor.execute("""
                INSERT OR REPLACE INTO stock_prices
                (stock_code, trade_date, open_price, high_price, low_price, close_price,
                 volume, change_pct, change_amount)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                code, trade_date,
                round(open_price, 2),
                round(high_price, 2),
                round(low_price, 2),
                round(close_price, 2),
                random.randint(100000, 10000000),
                round(change_pct * 100, 2),
                round(close_price - open_price, 2)
            ))

            base_price = close_price

    conn.commit()
    print("[OK] 股价数据填充完成")
    conn.close()

def main():
    """主函数"""
    print("=" * 50)
    print("文旅财报智能体 - 模拟数据初始化")
    print("=" * 50)

    # 初始化数据库
    init_database()

    # 填充数据
    seed_companies()
    seed_financial_data()
    seed_esg_data()
    seed_stock_prices()

    print("=" * 50)
    print("数据初始化完成！")
    print(f"数据库位置: {DB_PATH}")
    print("=" * 50)

if __name__ == "__main__":
    main()
