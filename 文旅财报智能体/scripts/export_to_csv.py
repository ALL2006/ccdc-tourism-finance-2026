"""
导出数据库数据为CSV格式

用法：
    python scripts/export_to_csv.py              # 导出所有数据到output目录
    python scripts/export_to_csv.py --companies    # 只导出公司列表
    python scripts/export_to_csv.py --financial     # 只导出财务数据
"""

import sys
import os
import csv
import sqlite3
import pandas as pd
from pathlib import Path

# 设置输出编码
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

DB_PATH = "data/database/tourism_finance.db"
OUTPUT_DIR = "data/output"

def export_all():
    """导出所有数据"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    # 导出公司列表
    df_companies = pd.read_sql_query(
        "SELECT * FROM companies ORDER BY company_type, company_name",
        conn
    )
    df_companies.to_csv(f"{OUTPUT_DIR}/companies.csv", index=False, encoding='utf-8-sig')
    print(f"✓ 已导出: {OUTPUT_DIR}/companies.csv")

    # 导出财务数据
    df_financial = pd.read_sql_query(
        """SELECT
            fd.stock_code,
            c.company_name,
            fd.report_date,
            fd.report_type,
            fd.revenue,
            fd.net_profit,
            fd.total_assets,
            fd.total_liabilities,
            fd.equity,
            fd.gross_profit_margin,
            fd.roe,
            fd.debt_to_asset_ratio
            fd.current_ratio
        FROM financial_data fd
        LEFT JOIN companies c ON fd.stock_code = c.stock_code
        ORDER BY fd.stock_code, fd.report_date DESC""",
        conn
    )
    df_financial.to_csv(f"{OUTPUT_DIR}/financial_data.csv", index=False, encoding='utf-8-sig')
    print(f"✓ 已导出: {OUTPUT_DIR}/financial_data.csv")

    # 导出行情数据
    df_prices = pd.read_sql_query(
        """SELECT
            sp.stock_code,
            c.company_name,
            sp.trade_date,
            sp.open_price,
            sp.high_price,
            sp.low_price,
            sp.close_price,
            sp.volume,
            sp.amount
        FROM stock_prices sp
        LEFT JOIN companies c ON sp.stock_code = c.stock_code
        ORDER BY sp.stock_code, sp.trade_date DESC
        LIMIT 1000""",
        conn
    )
    df_prices.to_csv(f"{OUTPUT_DIR}/stock_prices.csv", index=False, encoding='utf-8-sig')
    print(f"✓ 已导出: {OUTPUT_DIR}/stock_prices.csv")

    conn.close()
    print(f"\n📁 所有数据已导出到 {OUTPUT_DIR}/ 目录")
    print(f"   使用Excel打开CSV文件查看，不会有乱码")

def export_companies():
    """只导出公司列表"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    df_companies = pd.read_sql_query(
        "SELECT * FROM companies ORDER BY company_type, company_name",
        conn
    )
    df_companies.to_csv(f"{OUTPUT_DIR}/companies.csv", index=False, encoding='utf-8-sig')
    conn.close()
    print(f"✓ 已导出: {OUTPUT_DIR}/companies.csv")

def export_financial():
    """只导出财务数据"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    df_financial = pd.read_sql_query(
        """SELECT
            fd.stock_code,
            c.company_name,
            fd.report_date,
            fd.revenue,
            fd.net_profit,
            fd.roe,
            fd.gross_profit_margin
            fd.debt_to_asset_ratio
        FROM financial_data fd
        LEFT JOIN companies c ON fd.stock_code = c.stock_code
        ORDER BY fd.stock_code, fd.report_date DESC
        LIMIT 50""",
        conn
    )
    df_financial.to_csv(f"{OUTPUT_DIR}/financial_summary.csv", index=False, encoding='utf-8-sig')
    conn.close()
    print(f"✓ 已导出: {OUTPUT_DIR}/financial_summary.csv")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="导出数据库数据为CSV")
    parser.add_argument("--companies", action="store_true", help="只导出公司列表")
    parser.add_argument("--financial", action="store_true", help="只导出财务数据摘要")
    args = parser.parse_args()

    print("\n" + "="*60)
    print("  数据库导出工具")
    print("="*60)

    if args.companies:
        export_companies()
    elif args.financial:
        export_financial()
    else:
        export_all()
