"""
验证数据的真实性和合理性
"""

import sys
import sqlite3
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

DB_PATH = "data/database/tourism_finance.db"

def verify_latest_data():
    """验证最新一期数据的合理性"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("=" * 70)
    print("数据真实性验证 - 最新一期财务数据")
    print("=" * 70)

    # 获取最新一期的数据
    cursor.execute("""
        SELECT
            c.company_name,
            c.company_type,
            fd.report_date,
            fd.revenue,
            fd.net_profit
        FROM financial_data fd
        LEFT JOIN companies c ON fd.stock_code = c.stock_code
        WHERE fd.report_date = (
            SELECT MAX(report_date) FROM financial_data
        )
        ORDER BY c.company_type, c.company_name
    """)

    rows = cursor.fetchall()
    print(f"\n共{len(rows)}家公司的最新数据：\n")

    for row in rows:
        name, type_str, date, revenue, profit = row
        print(f"公司: {name}")
        print(f"  类型: {type_str}")
        print(f"  报告期: {date}")

        if revenue:
            # 营业收入单位转换（元→亿元）
            revenue_yi = revenue / 100000000
            print(f"  营业收入: {revenue_yi:.2f}亿元")
        else:
            print(f"  营业收入: 无数据")

        if profit:
            profit_yi = profit / 100000000
            print(f"  净利润: {profit_yi:.2f}亿元")
        else:
            print(f"  净利润: 无数据")
        print()

    conn.close()

def verify_data_continuity():
    """验证数据连续性"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("=" * 70)
    print("数据连续性验证 - 各公司历年数据量")
    print("=" * 70)

    cursor.execute("""
        SELECT
            c.company_name,
            COUNT(*) as total_count,
            COUNT(DISTINCT SUBSTR(fd.report_date, 1, 4)) as years_count
        FROM financial_data fd
        LEFT JOIN companies c ON fd.stock_code = c.stock_code
        GROUP BY fd.stock_code, c.company_name
        ORDER BY c.company_name
    """)

    rows = cursor.fetchall()

    print(f"\n{'公司名称':<15} {'总记录数':>10} {'年份数':>10}")
    print("-" * 40)
    for row in rows:
        name, total, years = row
        print(f"{name:<15} {total:>10} 条  {years:>10} 年")

    conn.close()

def check_unusual_values():
    """检查异常值"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("\n" + "=" * 70)
    print("异常值检查")
    print("=" * 70)

    # 检查负利润
    cursor.execute("""
        SELECT c.company_name, fd.report_date, fd.net_profit
        FROM financial_data fd
        LEFT JOIN companies c ON fd.stock_code = c.stock_code
        WHERE fd.net_profit IS NOT NULL AND fd.net_profit < 0
        ORDER BY fd.report_date DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()
    if rows:
        print(f"\n发现{len(rows)}条亏损记录（最新10条）：")
        for row in rows:
            name, date, profit = row
            loss_yi = profit / 100000000
            print(f"  {name} - {date}: 亏损 {loss_yi:.2f}亿元")
    else:
        print("\n未发现异常亏损记录")

    conn.close()

def main():
    print("\n数据真实性验证报告")
    print("=" * 70)
    print("\n数据来源说明：")
    print("  - 数据通过AKShare库获取")
    print("  - AKShare从东方财富等公开网站爬取数据")
    print("  - 本项目无法100%保证数据真实性")
    print("  - 建议与官方数据源交叉验证")
    print()

    verify_latest_data()
    verify_data_continuity()
    check_unusual_values()

    print("\n" + "=" * 70)
    print("验证建议：")
    print("=" * 70)
    print("1. 对比巨潮资讯网/东方财富官网数据")
    print("2. 检查上海/深圳证券交易所官方公告")
    print("3. 对比上市公司年报/季报原始数据")
    print("4. 使用同花顺等金融终端验证")
    print("=" * 70)

if __name__ == "__main__":
    main()
