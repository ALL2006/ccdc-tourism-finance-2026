"""
简明数据统计报告
"""

import sqlite3

DB_PATH = "data/database/tourism_finance.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("=" * 80)
print(" 已获取数据详细统计 - 8家公司数据明细")
print("=" * 80)

# 定义8家公司
COMPANIES = [
    ("sh600054", "黄山旅游", "景点旅游"),
    ("sz000888", "峨眉山A", "景点旅游"),
    ("sz002059", "云南旅游", "景点旅游"),
    ("sh600138", "中青旅", "旅行社"),
    ("sh601888", "中国中免", "旅行社"),
    ("sz300144", "宋城演艺", "文化娱乐"),
    ("sz000069", "华侨城A", "文化娱乐"),
    ("sh600754", "锦江酒店", "酒店餐饮"),
]

print("\n" + "=" * 80)
print(" 一、财务数据摘要 (financial_data)")
print("=" * 80)
print(f"{'公司名称':<15} {'股票代码':<12} {'数据条数':>8} {'年份跨度':>8} {'最早':>12} {'最新':>12}")
print("-" * 80)

for code, name, type_str in COMPANIES:
    cursor.execute("""
        SELECT
            COUNT(*) as count,
            MIN(report_date) as earliest,
            MAX(report_date) as latest,
            COUNT(DISTINCT SUBSTR(report_date, 1, 4)) as years
        FROM financial_data
        WHERE stock_code = ?
    """, (code,))

    row = cursor.fetchone()
    if row and row[0] > 0:
        count, earliest, latest, years = row
        print(f"{name:<15} {code:<12} {count:>8} 条  {years:>8} 年  {earliest:>12}  {latest:>12}")

print("\n" + "=" * 80)
print(" 二、股票行情数据 (stock_prices)")
print("=" * 80)
print(f"{'公司名称':<15} {'数据条数':>10} {'最早日期':>12} {'最新日期':>12}")
print("-" * 60)

for code, name, type_str in COMPANIES:
    cursor.execute("""
        SELECT
            COUNT(*) as count,
            MIN(trade_date) as earliest,
            MAX(trade_date) as latest
        FROM stock_prices
        WHERE stock_code = ?
    """, (code,))

    row = cursor.fetchone()
    if row and row[0] > 0:
        count, earliest, latest = row
        print(f"{name:<15} {count:>10} 条  {earliest:>12}  {latest:>12}")

print("\n" + "=" * 80)
print(" 三、详细财务报表数据")
print("=" * 80)

# 各类报表统计
tables_info = [
    ("balance_sheet", "资产负债表"),
    ("income_statement", "利润表"),
    ("cash_flow_statement", "现金流量表"),
    ("financial_indicators", "财务指标"),
]

for table_name, table_desc in tables_info:
    print(f"\n【{table_desc} - {table_name}】")
    print(f"{'公司名称':<15} {'数据条数':>8}")
    print("-" * 30)

    for code, name, type_str in COMPANIES:
        cursor.execute(f"""
            SELECT COUNT(*)
            FROM {table_name}
            WHERE stock_code = ?
        """, (code,))

        row = cursor.fetchone()
        count = row[0] if row else 0
        if count > 0:
            print(f"{name:<15} {count:>8} 条")

print("\n" + "=" * 80)
print(" 四、分红送股数据 (dividend_history)")
print("=" * 80)

print(f"{'公司名称':<15} {'数据条数':>8}")
print("-" * 30)

for code, name, type_str in COMPANIES:
    cursor.execute("""
        SELECT COUNT(*)
        FROM dividend_history
        WHERE stock_code = ?
    """, (code,))

    row = cursor.fetchone()
    count = row[0] if row else 0
    if count > 0:
        print(f"{name:<15} {count:>8} 条")

print("\n" + "=" * 80)
print(" 数据总结")
print("=" * 80)
print(f"共获取 {len(COMPANIES)} 家文旅公司的数据")
print(f"数据获取时间: 2026-02-02")
print(f"数据来源: AKShare API (从东方财富等公开网站爬取)")
print("\n详细数据已导出到: data/output/ 目录")
print("=" * 80)

conn.close()
