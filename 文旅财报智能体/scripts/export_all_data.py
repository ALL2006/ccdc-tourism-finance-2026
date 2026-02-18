"""
导出数据库所有数据到CSV文件（完整版）

不再有LIMIT限制，导出全部数据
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
    columns = [desc[0] for desc in cursor.description]

    with open(f"{OUTPUT_DIR}/companies.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {len(rows)} 条公司信息 → companies.csv")

def export_financial_data():
    """导出财务数据（全部）"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT fd.stock_code, c.company_name, fd.report_date, fd.report_type,
               fd.revenue, fd.net_profit, fd.total_assets, fd.total_liabilities,
               fd.equity, fd.gross_profit_margin, fd.roe, fd.debt_to_asset_ratio, fd.current_ratio
        FROM financial_data fd
        LEFT JOIN companies c ON fd.stock_code = c.stock_code
        ORDER BY fd.stock_code, fd.report_date DESC
    """)
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    with open(f"{OUTPUT_DIR}/financial_data_all.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {len(rows)} 条财务数据 → financial_data_all.csv")

def export_stock_prices():
    """导出股票行情（全部）"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT sp.stock_code, c.company_name, sp.trade_date,
               sp.open_price, sp.high_price, sp.low_price, sp.close_price, sp.volume, sp.amount
        FROM stock_prices sp
        LEFT JOIN companies c ON sp.stock_code = c.stock_code
        ORDER BY sp.stock_code, sp.trade_date DESC
    """)
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    with open(f"{OUTPUT_DIR}/stock_prices_all.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {len(rows)} 条行情数据 → stock_prices_all.csv")

def export_balance_sheet():
    """导出资产负债表（全部）"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT bs.stock_code, c.company_name, bs.report_date, bs.report_type
        FROM balance_sheet bs
        LEFT JOIN companies c ON bs.stock_code = c.stock_code
        ORDER BY bs.stock_code, bs.report_date DESC
        LIMIT 5
    """)

    # 先获取一行看看有哪些列
    sample = cursor.fetchone()
    if not sample:
        conn.close()
        print("⚠ 资产负债表没有数据")
        return

    # 重新查询全部数据
    cursor.execute("""
        SELECT bs.* FROM balance_sheet bs
        LEFT JOIN companies c ON bs.stock_code = c.stock_code
        ORDER BY bs.stock_code, bs.report_date DESC
    """)
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    with open(f"{OUTPUT_DIR}/balance_sheet_all.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {len(rows)} 条资产负债表 → balance_sheet_all.csv")

def export_income_statement():
    """导出利润表（全部）"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT bs.* FROM income_statement bs ORDER BY bs.stock_code, bs.report_date DESC")
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    with open(f"{OUTPUT_DIR}/income_statement_all.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {len(rows)} 条利润表 → income_statement_all.csv")

def export_cash_flow_statement():
    """导出现金流量表（全部）"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT cf.* FROM cash_flow_statement cf ORDER BY cf.stock_code, cf.report_date DESC")
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    with open(f"{OUTPUT_DIR}/cash_flow_statement_all.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {len(rows)} 条现金流量表 → cash_flow_statement_all.csv")

def export_financial_indicators():
    """导出财务指标（全部）"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT fi.* FROM financial_indicators fi ORDER BY fi.stock_code, fi.report_date DESC")
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    with open(f"{OUTPUT_DIR}/financial_indicators_all.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {len(rows)} 条财务指标 → financial_indicators_all.csv")

def export_dividend_history():
    """导出分红历史（全部）"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT dh.* FROM dividend_history dh
        LEFT JOIN companies c ON dh.stock_code = c.stock_code
        ORDER BY dh.stock_code, dh.dividend_year DESC
    """)
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    with open(f"{OUTPUT_DIR}/dividend_history_all.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {len(rows)} 条分红历史 → dividend_history_all.csv")

def export_quarterly_data():
    """导出季度数据（全部）"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT qd.stock_code, c.company_name, qd.year, qd.quarter, qd.revenue, qd.net_profit
        FROM quarterly_data qd
        LEFT JOIN companies c ON qd.stock_code = c.stock_code
        ORDER BY qd.stock_code, qd.year DESC, qd.quarter DESC
    """)
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    with open(f"{OUTPUT_DIR}/quarterly_data_all.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {len(rows)} 条季度数据 → quarterly_data_all.csv")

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

    summary = []
    for table_name, desc in tables:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            summary.append((table_name, desc, count))
        except:
            summary.append((table_name, desc, 0))

    conn.close()

    with open(f"{OUTPUT_DIR}/data_summary.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['table_name', 'description', 'record_count'])
        for row in summary:
            writer.writerow(row)

    print(f"✓ 已导出: 数据统计 → data_summary.csv")

def export_all():
    """导出所有数据"""
    print("\n" + "=" * 60)
    print(" 开始导出全部数据...")
    print("=" * 60 + "\n")

    export_data_summary()
    export_companies()
    export_financial_data()
    export_quarterly_data()
    export_stock_prices()
    export_balance_sheet()
    export_income_statement()
    export_cash_flow_statement()
    export_financial_indicators()
    export_dividend_history()

    print("\n" + "=" * 60)
    print(" 全部数据导出完成！")
    print("=" * 60)
    print(f"\n所有CSV文件已保存到: {OUTPUT_DIR}/ 目录")
    print("用Excel打开CSV文件查看，不会有乱码！")

if __name__ == "__main__":
    export_all()
