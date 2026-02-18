"""
简化版数据导出工具

使用SQLite直接导出，避免pandas的SQL解析问题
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
    print(f"✓ 已导出: {OUTPUT_DIR}/companies.csv")
    print(f"   股票代码 | 公司名称 | 公司类型")
    for row in rows[:5]:
        print(f"   {row[0]:<12} | {row[1]:<12} | {row[2]:<12}")

def export_financial_data():
    """导出财务数据"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT fd.stock_code, c.company_name, fd.report_date, fd.report_type,
               fd.revenue, fd.net_profit
        FROM financial_data fd
        LEFT JOIN companies c ON fd.stock_code = c.stock_code
        ORDER BY fd.stock_code, fd.report_date DESC
        LIMIT 50
    """)
    rows = cursor.fetchall()

    with open(f"{OUTPUT_DIR}/financial_data.csv", 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['stock_code', 'company_name', 'report_date', 'report_type',
                          'revenue', 'net_profit'])
        for row in rows:
            writer.writerow(row)

    conn.close()
    print(f"✓ 已导出: {OUTPUT_DIR}/financial_data.csv")
    print(f"   股票代码 | 公司名称 | 报告期 | 营业收入 | 净利润")
    for row in rows[:5]:
        print(f"   {row[0]:<12} | {row[1]:<12} | {row[2]:<12} | {row[4]:>12.0f}")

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

    print(f"✓ 已导出: {OUTPUT_DIR}/data_summary.csv")
    print("\n数据统计：")
    print(f"{'表名':<20} {'描述':<20} {'记录数':>10}")
    print("-" * 50)
    for row in summary:
        print(f"{row[0]:<20} {row[1]:<20} {row[2]:>10}")

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  数据库导出工具（简化版）")
    print("=" * 60)
    print("\n选择导出内容：")
    print("1. 查看数据统计")
    print("2. 导出公司列表")
    print("3. 导出财务数据")

    choice = input("\n请选择 (1/2/3): ").strip()

    if choice == '1':
        export_data_summary()
    elif choice == '2':
        export_companies()
    elif choice == '3':
        export_financial_data()
    else:
        export_data_summary()
        export_companies()
        export_financial_data()

    print(f"\n📁 所有CSV文件已保存到: {OUTPUT_DIR}/ 目录")
    print(f"   请用Excel打开查看，不会有乱码！")
