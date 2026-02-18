"""
数据查看脚本

快速查看数据库中的数据内容。

使用方法：
    python scripts/view_data.py              # 查看概览
    python scripts/view_data.py --companies  # 查看公司列表
    python scripts/view_data.py --prices     # 查看行情数据
    python scripts/view_data.py --financial  # 查看财务数据
"""

import sys
import sqlite3
from pathlib import Path
from typing import Dict, List

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
from data.repository.finance_repo import FinanceRepository


def print_summary():
    """打印数据库概览"""
    repo = FinanceRepository()
    summary = repo.get_data_summary()

    print("\n" + "="*60)
    print("数据库概览")
    print("="*60)
    for table, count in summary.items():
        if count > 0:
            print(f"  {table:25} {count:>6} 条")
    print()


def print_companies():
    """打印公司列表"""
    repo = FinanceRepository()
    companies = repo.get_all_companies()

    print("\n" + "="*60)
    print("公司列表")
    print("="*60)
    print(f"{'股票代码':<12} {'公司名称':<12} {'类型':<12}")
    print("-"*60)
    for c in companies:
        print(f"{c['stock_code']:<12} {c['company_name']:<12} {c['company_type']:<12}")
    print()


def print_stock_prices(stock_code: str = None, limit: int = 10):
    """打印行情数据"""
    repo = FinanceRepository()

    if stock_code:
        prices = repo.get_stock_prices(stock_code, limit=limit)
    else:
        # 获取第一家公司作为示例
        companies = repo.get_all_companies()
        if companies:
            prices = repo.get_stock_prices(companies[0]['stock_code'], limit=limit)
            stock_code = companies[0]['stock_code']
        else:
            print("没有公司数据")
            return

    print("\n" + "="*60)
    print(f"行情数据 - {stock_code}（最新{len(prices)}条）")
    print("="*60)
    print(f"{'交易日期':<12} {'开盘':>8} {'最高':>8} {'最低':>8} {'收盘':>8} {'成交量':>12}")
    print("-"*60)
    for p in prices[:limit]:
        close = p.get('close_price') or 0
        volume = p.get('volume') or 0
        print(f"{p['trade_date']:<12} "
              f"{p.get('open_price') or 0:>8.2f} "
              f"{p.get('high_price') or 0:>8.2f} "
              f"{p.get('low_price') or 0:>8.2f} "
              f"{close:>8.2f} "
              f"{volume:>12.0f}")
    print()


def print_financial_data(stock_code: str = None):
    """打印财务数据"""
    repo = FinanceRepository()

    if not stock_code:
        companies = repo.get_all_companies()
        if companies:
            stock_code = companies[0]['stock_code']
        else:
            print("没有公司数据")
            return

    data = repo.get_company_data(stock_code)
    company = repo.get_company_info(stock_code)

    print("\n" + "="*60)
    print(f"财务数据 - {company['company_name'] if company else stock_code}")
    print("="*60)
    print(f"{'报告期':<12} {'营业收入':>15} {'净利润':>15} {'总资产':>15}")
    print("-"*60)
    for d in data[:10]:
        revenue = d.get('revenue') or 0
        net_profit = d.get('net_profit') or 0
        total_assets = d.get('total_assets') or 0
        print(f"{d['report_date']:<12} "
              f"{revenue:>15,.0f} "
              f"{net_profit:>15,.0f} "
              f"{total_assets:>15,.0f}")
    print()


def main():
    import argparse

    parser = argparse.ArgumentParser(description="查看数据库数据")
    parser.add_argument("--companies", action="store_true", help="查看公司列表")
    parser.add_argument("--prices", action="store_true", help="查看行情数据")
    parser.add_argument("--financial", action="store_true", help="查看财务数据")
    parser.add_argument("--code", type=str, help="指定股票代码")
    args = parser.parse_args()

    if args.companies:
        print_companies()
    elif args.prices:
        print_stock_prices(args.code)
    elif args.financial:
        print_financial_data(args.code)
    else:
        print_summary()
        print_companies()
        print_stock_prices()
        print_financial_data()


if __name__ == "__main__":
    main()
