"""
数据质量检查脚本
"""
import sqlite3
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, r'E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体\backend')

DB_PATH = 'data/database/tourism_finance.db'

def check_data_quality():
    """检查数据质量"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print('=' * 60)
    print('[数据质量检查报告]')
    print('=' * 60)
    print()

    # 1. 检查公司信息
    cursor.execute("SELECT COUNT(*) FROM companies")
    company_count = cursor.fetchone()[0]
    print('[1] 公司信息表')
    print('  记录数: ' + str(company_count) + '家公司')
    if company_count < 8:
        print('  状态: 警告不足，需要8家公司')
    else:
        print('  状态: 正常')
    print()

    # 2. 检查财务数据
    cursor.execute("SELECT stock_code, COUNT(*) FROM financial_data")
    financial_stats = cursor.fetchall()
    print('[2] 财务数据表')
    for stat in financial_stats:
        stock_code, total = stat
        print(f'   {stock_code}:10s} {total:5d}条记录')
        if total < 50:
            print('      状态: 数据较少')
    print()

    # 3. 检查关键字段空值
    cursor.execute("""
        SELECT stock_code, COUNT(*) FROM financial_data
        WHERE revenue IS NULL OR roe IS NULL OR net_profit IS NULL
    """)
    null_count = cursor.fetchone()[0]
    print('[3] 关键字段空值')
    print(f'  空值记录数: {null_count}')
    percent = int((766 - null_count) / 766 * 100) if null_count > 0 else 0
    print(f'  完整度: {percent}%')
    if percent < 90:
        print('  状态: 需要改进')
    print()

    # 4. 检查数据年份覆盖
    cursor.execute("SELECT stock_code, COUNT(DISTINCT report_date) FROM financial_data")
    year_stats = cursor.fetchall()
    print('[4] 数据年份覆盖')
    for stat in year_stats:
        stock_code, years = stat
        print(f'   {stock_code}:10s} 年份数: {years:5d}年')
        if years < 3:
            print(f'      状态: 数据不足，建议至少3年')
        else:
            print('      状态: 良好')
    print()

    conn.close()

    print()
    print('[问题汇总]')
    print('=' * 60)
    print()

    issues = []

    # 公司数量不足
    if company_count < 8:
        issues.append('公司数量不足8家，建议添加缺失公司')

    # 数据量不足
    for stat in financial_stats:
        if stat[1] < 50:
            issues.append(f'{stat[0]}财务数据少于50条')

    # 数据质量问题
    if null_count > 50:
        issues.append(f'关健字段空值率过高({percent}%)')

    # 输出建议
    print('[改进建议]')
    print('1. 修复字段映射配置，解决ROE等字段N/A问题')
    print('2. 补充分红数据获取功能')
    print('3. 一键更新所有公司数据，确保每年数据完整')
    print('4. 建立数据质量监控机制')
    print()

    if issues:
        print(f'发现问题：{len(issues)}个')
        print('建议：')
        for issue in issues:
            print(f'  - {issue}')

    if not issues:
        print('数据质量良好！')
    print()

if __name__ == '__main__':
    check_data_quality()
