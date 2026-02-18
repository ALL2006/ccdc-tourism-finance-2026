"""
数据质量检查脚本（安全版本）
"""
import sqlite3
import sys
from pathlib import Path

# 添加backend到路径
backend_path = r'E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体\backend'

DB_PATH = 'data/database/tourism_finance.db'

def check_data_quality():
    """检查数据质量"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    sys.stdout.reconfigure(encoding='utf-8')

    print('=' * 60)
    sys.stdout.write('[数据质量检查报告]\n')
    print('=' * 60)
    sys.stdout.write('\n')

    # 1. 检查公司信息
    cursor.execute("SELECT COUNT(*) FROM companies")
    company_count = cursor.fetchone()[0]
    sys.stdout.write('[1] 公司信息表\n')
    sys.stdout.write('  记录数: ' + str(company_count) + '家公司\n')
    if company_count < 8:
        sys.stdout.write('  状态: 警告不足，需要8家公司\n')
    else:
        sys.stdout.write('  状态: 正常\n')
    sys.stdout.write('\n')

    # 2. 检查财务数据
    cursor.execute("SELECT stock_code, COUNT(*) FROM financial_data")
    financial_stats = cursor.fetchall()
    sys.stdout.write('[2] 财务数据表\n')
    for stat in financial_stats:
        stock_code, total = stat
        sys.stdout.write('   ' + stock_code + ': ' + str(total) + '条记录\n')
    if total < 50:
            sys.stdout.write('      状态: 数据较少\n')
        sys.stdout.write('\n')

    # 3. 检查关键字段空值
    cursor.execute("""
        SELECT stock_code, COUNT(*) FROM financial_data
        WHERE revenue IS NULL OR roe IS NULL OR net_profit IS NULL
        """)
    null_count = cursor.fetchone()[0]
    sys.stdout.write('[3] 关键字段空值\n')
    sys.stdout.write('  空值记录数: ' + str(null_count) + '\n')
    if null_count > 0:
        percent = int((766 - null_count) / 766 * 100)
        sys.stdout.write('  空值率: ' + str(percent) + '%\n')
        if percent > 30:
            sys.stdout.write('      状态: 需要改进\n')
        sys.stdout.write('\n')
    else:
            sys.stdout.write('      状态: 良好\n')
        sys.stdout.write('\n')

    # 4. 检查数据年份覆盖
    cursor.execute("SELECT stock_code, COUNT(DISTINCT report_date) FROM financial_data")
    year_stats = cursor.fetchall()
    sys.stdout.write('[4] 数据年份覆盖\n')
    for stat in year_stats:
        stock_code, years = stat
        sys.stdout.write('   ' + stock_code + ': ' + str(years) + '年份数: ' + str(len(years)) + '年\n')
        if years < 3:
            sys.stdout.write('      状态: 数据不足，建议至少3年\n')
        else:
            sys.stdout.write('      状态: 良好\n')
        sys.stdout.write('\n')

    conn.close()

    sys.stdout.write('\n')
    sys.stdout.write('[问题汇总]\n')
    sys.stdout.write('=' * 60)
    sys.stdout.write('\n')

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
        issues.append(f'关健字段空值率{null_count / 766 * 100:.1f}%')

    # 输出建议
    sys.stdout.write('[改进建议]\n')
    sys.stdout.write('1. 修复字段映射配置，解决ROE等字段N/A问题\n')
    sys.stdout.write('2. 补充红数据获取功能\n')
    sys.stdout.write('3. 优化数据更新流程，一键更新所有公司数据\n')
    sys.stdout.write('4. 添加数据质量监控，定期检查数据完整性\n')

    if issues:
        sys.stdout.write('发现问题：' + str(len(issues)) + '个\n')
        sys.stdout.write('建议：\n')
        for issue in issues:
            sys.stdout.write('  - ' + issue + '\n')
    else:
        sys.stdout.write('数据质量良好！\n')

    sys.stdout.write('\n')

if __name__ == '__main__':
    check_data_quality()