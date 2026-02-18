"""
数据质量检查脚本（简化版）
"""
import sys
import sqlite3

# 添加backend到路径
sys.path.insert(0, 'E:\\工作区\\中国大学生计算机设计大赛\\数据主题赛\\文旅财报智能体\\backend')

from pathlib import Path

# 数据库路径
DB_PATH = 'data/database/tourism_finance.db'

def check_data_quality():
    """检查数据质量"""
    print('=' * 60)
    print('【数据质量检查报告】')
    print('=' * 60)
    print()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. 检查公司信息
    cursor.execute("SELECT COUNT(*) FROM companies")
    company_count = cursor.fetchone()[0]
    print(f'【1. 公司信息表】')
    print(f'  记录数：{company_count}/8')
    print(f'  状态：{"正常" if company_count == 8 else "异常"}')
    print()

    # 2. 检查财务数据
    cursor.execute("SELECT stock_code, COUNT(*) FROM financial_data")
    financial_rows = cursor.fetchall()
    print(f'【2. 财务数据表】')
    total_records = sum(row[1] for row in financial_rows)
    print(f'  总记录数：{total_records}')
    print(f'  公司覆盖：{len(financial_rows)}/8')
    print()

    # 3. 检查关键字段完整性
    cursor.execute("""
        SELECT stock_code,
               COUNT(CASE WHEN revenue IS NOT NULL OR revenue > 0) as has_revenue,
               COUNT(CASE WHEN roe IS NOT NULL OR roe > 0) as has_roe,
               COUNT(CASE WHEN net_profit IS NOT NULL OR net_profit > 0) as has_profit,
               COUNT(CASE WHEN debt_to_asset_ratio IS NOT NULL OR debt_to_asset_ratio > 0) as has_debt_ratio
        FROM financial_data
    """)

    keyword_stats = cursor.fetchall()
    print(f'【3. 关键字段完整性】')
    for stat in keyword_stats:
        stock_code, has_revenue, has_roe, has_profit, has_debt_ratio = stat
        total = has_revenue + has_roe + has_profit + has_debt_ratio
        percent = int(total / 4 * 100)
        print(f'  {stock_code:10s} 关键字段完整度：{percent}%')

    # 4. 检查数据覆盖年份
    cursor.execute("SELECT stock_code, COUNT(DISTINCT report_date) FROM financial_data")
    year_stats = cursor.fetchall()
    print(f'【4. 数据年份覆盖】')
    for stat in year_stats:
        stock_code, years = stat
        print(f'  {stock_code:10s} 年份覆盖：{years}年')

    # 5. 问题汇总
    issues = []
    if company_count < 8:
        issues.append(f"公司数量不足：{company_count}/8")
    if any(stat[3] < 80 for stat in keyword_stats):
        issues.append(f"{stock_code}: 关键字段不完整（{stat[3]}%）")

    conn.close()

    print()
    print('=' * 60)
    print('【问题汇总】')
    if issues:
        for issue in issues:
            print(f'- {issue}')
        else:
        print('未发现重大数据问题')
    print()

if __name__ == '__main__':
    check_data_quality()