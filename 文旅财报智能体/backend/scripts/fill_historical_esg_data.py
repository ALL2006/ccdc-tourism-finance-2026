"""
历史ESG数据回填脚本

为8家目标文旅上市公司回填2019-2025年的历史ESG数据。

使用方法：
    python fill_historical_esg_data.py
    python fill_historical_esg_data.py --year 2024
    python fill_historical_esg_data.py --company sh600054
"""

import sys
import io

# 设置标准输出编码为UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr, encoding='utf-8')

import sys
import time
from pathlib import Path
from datetime import datetime

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.collectors.esg_real_collector import RealESGCollector


def fill_historical_data(stock_codes: list = None, years: list = None):
    """
    回填历史ESG数据

    Args:
        stock_codes: 股票代码列表（None表示全部）
        years: 年份列表（None表示2019-2025）
    """
    # 目标公司列表
    all_companies = [
        ("sh600054", "黄山旅游"),
        ("sz000888", "峨眉山A"),
        ("sz002059", "云南旅游"),
        ("sh600138", "中青旅"),
        ("sh601888", "中国中免"),
        ("sz300144", "宋城演艺"),
        ("sz000069", "华侨城A"),
        ("sh600754", "锦江酒店")
    ]

    # 目标年份
    if years is None:
        current_year = datetime.now().year
        years = list(range(2019, current_year + 1))

    # 筛选公司
    if stock_codes:
        companies = [(code, name) for code, name in all_companies if code in stock_codes]
    else:
        companies = all_companies

    # 初始化数据采集器
    db_path = "data/database/tourism_finance.db"
    collector = RealESGCollector(db_path)

    print("=" * 60)
    print("历史ESG数据回填")
    print("=" * 60)
    print(f"目标公司: {len(companies)}家")
    print(f"目标年份: {min(years)}-{max(years)}")
    print(f"总计数据: {len(companies) * len(years)}条")
    print("=" * 60)

    success_count = 0
    fail_count = 0
    results = []

    # 逐公司逐年份采集数据
    for stock_code, company_name in companies:
        print(f"\n{'=' * 60}")
        print(f"开始采集: {company_name} ({stock_code})")
        print(f"{'=' * 60}")

        company_results = []

        for year in years:
            print(f"\n年份: {year}")
            try:
                esg_data = collector.collect_all_dimensions(stock_code, year)
                company_results.append({
                    "year": year,
                    "esg_score": "N/A",  # 需要计算
                    "success": True
                })
                success_count += 1

                # 避免请求过快
                time.sleep(0.5)

            except Exception as e:
                print(f"  ✗ 采集失败: {e}")
                company_results.append({
                    "year": year,
                    "error": str(e),
                    "success": False
                })
                fail_count += 1

        results.append({
            "stock_code": stock_code,
            "company_name": company_name,
            "years": company_results
        })

    # 输出汇总报告
    print(f"\n{'=' * 60}")
    print("回填完成！数据汇总")
    print(f"{'=' * 60}")
    print(f"成功: {success_count}条")
    print(f"失败: {fail_count}条")
    print(f"总计: {success_count + fail_count}条")
    print(f"{'=' * 60}\n")

    # 输出详细结果
    print("详细结果:")
    print("-" * 60)
    for result in results:
        print(f"\n{result['company_name']} ({result['stock_code']}):")
        for year_result in result['years']:
            year = year_result['year']
            if year_result.get('success'):
                print(f"  {year}: ✓ 成功")
            else:
                error = year_result.get('error', '未知错误')
                print(f"  {year}: ✗ 失败 - {error}")


def fill_single_year(year: int):
    """回填单个年份的所有公司数据"""
    print(f"回填 {year} 年所有公司ESG数据...")
    fill_historical_data(years=[year])


def fill_single_company(stock_code: str):
    """回填单个公司的所有年份数据"""
    print(f"回填 {stock_code} 所有年份ESG数据...")
    fill_historical_data(stock_codes=[stock_code])


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='回填历史ESG数据')
    parser.add_argument('--year', type=int, help='指定年份')
    parser.add_argument('--company', type=str, help='指定股票代码')
    parser.add_argument('--all', action='store_true', help='回填所有公司所有年份')

    args = parser.parse_args()

    if args.all:
        fill_historical_data()
    elif args.year:
        if args.company:
            fill_historical_data(stock_codes=[args.company], years=[args.year])
        else:
            fill_single_year(args.year)
    elif args.company:
        fill_single_company(args.company)
    else:
        # 默认：回填当年数据
        current_year = datetime.now().year
        fill_single_year(current_year)


if __name__ == "__main__":
    main()
