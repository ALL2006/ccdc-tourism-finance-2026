#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
导入32年历史财务数据
从大赛项目的CSV文件导入完整历史数据（1993-2025）
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import sqlite3

# 源数据路径
SOURCE_CSV = Path("E:/工作区/中国大学生计算机设计大赛/数据主题赛/data/output/financial_data_all.csv")
# 目标数据库
TARGET_DB = Path(__file__).parent.parent / "data" / "database" / "tourism_finance.db"


def import_historical_data():
    """导入历史数据到数据库"""
    print("=" * 60)
    print("导入32年历史财务数据")
    print("=" * 60)

    # 检查源文件
    if not SOURCE_CSV.exists():
        print(f"[ERROR] 源文件不存在: {SOURCE_CSV}")
        return

    print(f"\n[1/3] 读取数据源: {SOURCE_CSV}")
    try:
        df = pd.read_csv(SOURCE_CSV)
    except Exception as e:
        print(f"[ERROR] 读取CSV失败: {e}")
        return

    print(f"  总记录数: {len(df)}")
    print(f"  日期范围: {df['report_date'].min()} ~ {df['report_date'].max()}")
    print(f"  覆盖公司: {df['stock_code'].nunique()} 家")

    # 连接数据库
    print(f"\n[2/3] 连接数据库: {TARGET_DB}")
    conn = sqlite3.connect(TARGET_DB)
    cursor = conn.cursor()

    # 导入数据
    print(f"\n[3/3] 导入数据...")
    imported = 0
    skipped = 0
    errors = 0

    for idx, row in df.iterrows():
        try:
            # 处理NaN值
            revenue = row.get('revenue') if pd.notna(row.get('revenue')) else None
            net_profit = row.get('net_profit') if pd.notna(row.get('net_profit')) else None
            total_assets = row.get('total_assets') if pd.notna(row.get('total_assets')) else None
            total_liabilities = row.get('total_liabilities') if pd.notna(row.get('total_liabilities')) else None
            equity = row.get('equity') if pd.notna(row.get('equity')) else None
            gross_profit_margin = row.get('gross_profit_margin') if pd.notna(row.get('gross_profit_margin')) else None
            roe = row.get('roe') if pd.notna(row.get('roe')) else None
            debt_to_asset_ratio = row.get('debt_to_asset_ratio') if pd.notna(row.get('debt_to_asset_ratio')) else None
            current_ratio = row.get('current_ratio') if pd.notna(row.get('current_ratio')) else None

            cursor.execute("""
                INSERT OR REPLACE INTO financial_data
                (stock_code, report_date, report_type, revenue, net_profit,
                 total_assets, total_liabilities, owner_equities,
                 gross_profit_margin, roe, debt_to_asset_ratio, current_ratio)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row['stock_code'],
                row['report_date'],
                row.get('report_type', 'annual'),
                revenue,
                net_profit,
                total_assets,
                total_liabilities,
                equity,
                gross_profit_margin,
                roe,
                debt_to_asset_ratio,
                current_ratio
            ))
            imported += 1

            # 显示进度
            if imported % 100 == 0:
                print(f"  已导入: {imported}/{len(df)}")

        except Exception as e:
            errors += 1
            if errors <= 5:  # 只显示前5个错误
                print(f"  [WARN] 导入失败 {row['stock_code']} {row['report_date']}: {e}")

    conn.commit()

    # 统计结果
    print(f"\n" + "=" * 60)
    print("导入完成！")
    print("=" * 60)
    print(f"  成功导入: {imported} 条")
    print(f"  跳过记录: {skipped} 条")
    print(f"  错误记录: {errors} 条")

    # 显示导入后的数据统计
    cursor.execute("SELECT COUNT(*) FROM financial_data")
    total_count = cursor.fetchone()[0]
    print(f"\n数据库总记录数: {total_count}")

    cursor.execute("""
        SELECT stock_code, COUNT(*) as count
        FROM financial_data
        GROUP BY stock_code
        ORDER BY stock_code
    """)
    print("\n各公司记录数:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]} 条")

    cursor.execute("SELECT MIN(report_date), MAX(report_date) FROM financial_data")
    min_date, max_date = cursor.fetchone()
    print(f"\n日期范围: {min_date} ~ {max_date}")

    conn.close()
    print(f"\n数据库位置: {TARGET_DB}")
    print("=" * 60)


if __name__ == "__main__":
    import_historical_data()
