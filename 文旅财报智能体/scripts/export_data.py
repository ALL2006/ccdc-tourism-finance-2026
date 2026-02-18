"""
数据库数据导出工具（无交互版）

直接运行即可导出所有数据到CSV文件
用Excel打开CSV文件查看，不会有乱码

用法：
    python scripts/export_data.py              # 导出所有数据
"""

import sys
import os
import sqlite3
import csv
from pathlib import Path

# 设置UTF-8输出
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

DB_PATH = "data/database/tourism_finance.db"
OUTPUT_DIR = "data/output"

def export_companies():
    """导出公司列表"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM companies ORDER BY company_type, company_name")
    rows = cursor.fetchall()

    with open(f"{OUTPUT_DIR}/companies.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['stock_code', 'company_name', 'company_type'])
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"  已导出: {OUTPUT_DIR}/companies.csv")

def export_financial():
    """导出财务数据"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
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
            fd.debt_to_asset_ratio,
            fd.current_ratio
        FROM financial_data fd
        LEFT JOIN companies c ON fd.stock_code = c.stock_code
        ORDER BY fd.stock_code, fd.report_date DESC
        LIMIT 100
    """)
    rows = cursor.fetchall()

    with open(f"{OUTPUT_DIR}/financial_data.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['stock_code', 'company_name', 'report_date', 'report_type',
                          'revenue', 'net_profit', 'total_assets', 'total_liabilities',
                          'equity', 'gross_profit_margin', 'roe', 'debt_to_asset_ratio', 'current_ratio'])
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"  已导出: {OUTPUT_DIR}/financial_data.csv")

def export_data_summary():
    """导出数据统计"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    tables = [
        ('companies', '公司信息'),
        ('financial_data', '财务数据'),
        ('quarterly_data', '季度数据'),
        ('stock_prices', '股票行情'),
        ('balance_sheet', '资产负债表'),
        ('income_statement', '利润表'),
        ('cash_flow_statement', '现金流量表'),
        ('financial_indicators', '财务指标'),
        ('dividend_history', '分红历史')
    ]

    with open(f"{OUTPUT_DIR}/data_summary.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['table_name', 'description', 'record_count'])
        for table_name, desc in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                writer.writerow([table_name, desc, count])
            except:
                writer.writerow([table_name, desc, 0])

    conn.close()
    print(f" 已导出: {OUTPUT_DIR}/data_summary.csv")

def export_stock_prices():
    """导出股票行情"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            sp.stock_code,
            c.company_name,
            sp.trade_date,
            sp.open_price,
            sp.high_price,
            sp.low_price,
            sp.close_price,
            sp.volume
        FROM stock_prices sp
        LEFT JOIN companies c ON sp.stock_code = c.stock_code
        ORDER BY sp.stock_code, sp.trade_date DESC
        LIMIT 500
    """)
    rows = cursor.fetchall()

    with open(f"{OUTPUT_DIR}/stock_prices.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['stock_code', 'company_name', 'trade_date',
                          'open_price', 'high_price', 'low_price', 'close_price', 'volume'])
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f" 已导出: {OUTPUT_DIR}/stock_prices.csv")

def export_all():
    """导出所有数据"""
    export_data_summary()
    export_companies()
    export_financial()
    export_stock_prices()

    print(f"\n 所有CSV文件已保存到: {OUTPUT_DIR}/ 目录")
    print(" 用Excel打开CSV文件查看，不会有乱码！")

if __name__ == "__main__":
    import sys

    print("\n" + "=" * 60)
    print(" 数据库导出工具（无交互版）")
    print("=" * 60)
    print("\n正在导出数据...")

    export_all()

    print("\n导出完成！")
    print("请用Excel打开CSV文件查看数据")
