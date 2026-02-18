"""
简单数据质量检查
"""
import sys
sys.path.insert(0, 'E:\\工作区\\中国大学生计算机设计大赛\\数据主题赛\\文旅财报智能体\\backend')

import sqlite3

def check_data_quality():
    """检查数据质量"""
    conn = sqlite3.connect('data/database/tourism_finance.db')
    cursor = conn.cursor()

    print('=' * 60)
    print('【数据质量检查报告】')
    print('=' * 60)
    print()

    # 1. 检查公司信息
    cursor.execute("SELECT COUNT(*) FROM companies")
    company_count = cursor.fetchone()[0]
    print(f'1. 公司信息表：{company_count}家公司')
    if company_count < 8:
        print(f'   證告：需要8家公司，当前仅{company_count}家')
    print()

    # 2. 检查财务数据
    cursor.execute("SELECT stock_code, COUNT(*) FROM financial_data")
    financial_stats = cursor.fetchall()
    print(f'2. 财务数据表：')
    total_records = 0
    for stat in financial_stats:
        stock_code, count = stat
        print(f'   {stock_code}:10s} {count:5d}条')
        total_records += count
    print(f'   总计：{total_records}条记录')
    print()

    # 3. 检查关键字段完整性
    cursor.execute("""
        SELECT COUNT(*) FROM financial_data
        WHERE revenue IS NULL OR roe IS NULL OR net_profit IS NULL
    """)
    null_count = cursor.fetchone()[0]
    percent = int((total_records - null_count) / total_records * 100) if total_records > 0 else 0
    print(f'3. 关键字段完整度：{100-percent}%（{null_count}/{total_records}条记录为空）')
    if null_count > 0:
        print(f'   警告：{null_count}条记录关键字段为空，影响分析准确性')
    print()

    # 4. 检查数据年份覆盖
    cursor.execute("SELECT stock_code, COUNT(DISTINCT report_date) FROM financial_data")
    year_stats = cursor.fetchall()
    print(f'4. 数据年份覆盖：')
    companies_with_data = 0
    for stat in year_stats:
        stock_code, years = stat
        if years >= 3:
            companies_with_data += 1
    print(f'   {stock_code}:10s} 有{years}年数据（良好）')
        print()

    # 5. 问题汇总
    issues = []
    if company_count < 8:
        issues.append(f"公司数据不足：{company_count}/8")
    if null_count > total_records * 0.2:
        issues.append(f"关键字段空值率过高：{percent:.1f}%")

    conn.close()

    print()
    print('【改进建议】')
    print(f'1. 修复字段映射配置，解决ROE等字段N/A问题')
    print(f'2. 完善数据获取流程，补充缺失的指标数据')
    print(f'3. 建立数据更新机制，定期刷新所有公司数据')
    print(f'4. 添加数据质量监控，定期检查数据完整性')
    print()

    if issues:
        print(f'发现{len(issues)}个问题需要处理')
    else:
        print('数据质量良好，无重大问题！')

if __name__ == '__main__':
    check_data_quality()
