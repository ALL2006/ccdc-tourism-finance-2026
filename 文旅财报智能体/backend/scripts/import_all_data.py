#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整数据导入脚本
从大赛项目导入全部16,211条数据记录
"""

import sys
from pathlib import Path
import pandas as pd
import sqlite3

# 源数据目录
SOURCE_DIR = Path("E:/工作区/中国大学生计算机设计大赛/数据主题赛/data/output")
# 目标数据库
TARGET_DB = Path(__file__).parent.parent / "data" / "database" / "tourism_finance.db"


def import_stock_prices(conn):
    """导入股价数据（11,640条）"""
    print("\n[1/7] 导入股价数据...")
    csv_file = SOURCE_DIR / "stock_prices_all.csv"

    if not csv_file.exists():
        print(f"  文件不存在: {csv_file}")
        return 0

    df = pd.read_csv(csv_file)
    cursor = conn.cursor()

    imported = 0
    for _, row in df.iterrows():
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO stock_prices
                (stock_code, trade_date, open_price, high_price, low_price, close_price,
                 volume, amount, change_pct, change_amount)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row['stock_code'],
                row.get('trade_date') or row.get('日期'),
                row.get('open_price') or row.get('开盘'),
                row.get('high_price') or row.get('最高'),
                row.get('low_price') or row.get('最低'),
                row.get('close_price') or row.get('收盘'),
                row.get('volume') or row.get('成交量'),
                row.get('amount') or row.get('成交额'),
                row.get('change_pct') or row.get('涨跌幅'),
                row.get('change_amount') or row.get('涨跌额')
            ))
            imported += 1
        except Exception as e:
            pass  # 跳过无法导入的记录

    conn.commit()
    print(f"  导入完成: {imported} 条")
    return imported


def import_financial_indicators(conn):
    """导入财务指标数据（766条）"""
    print("\n[2/7] 导入财务指标数据...")
    csv_file = SOURCE_DIR / "financial_indicators_all.csv"

    if not csv_file.exists():
        print(f"  文件不存在: {csv_file}")
        return 0

    df = pd.read_csv(csv_file)
    cursor = conn.cursor()

    imported = 0
    for _, row in df.iterrows():
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO financial_indicators
                (stock_code, report_date, report_type,
                 roe, roa, gross_profit_margin, net_profit_margin,
                 debt_to_asset_ratio, current_ratio, quick_ratio,
                 revenue_growth_rate, profit_growth_rate)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row['stock_code'],
                row.get('report_date', ''),
                row.get('report_type', 'annual'),
                row.get('roe'),
                row.get('roa'),
                row.get('gross_profit_margin'),
                row.get('net_profit_margin'),
                row.get('debt_to_asset_ratio'),
                row.get('current_ratio'),
                row.get('quick_ratio'),
                row.get('revenue_growth_rate'),
                row.get('profit_growth_rate')
            ))
            imported += 1
        except Exception as e:
            pass  # 跳过无法导入的记录

    conn.commit()
    print(f"  导入完成: {imported} 条")
    return imported


def import_income_statement(conn):
    """导入利润表数据（766条）"""
    print("\n[3/7] 导入利润表数据...")
    csv_file = SOURCE_DIR / "income_statement_all.csv"

    if not csv_file.exists():
        print(f"  文件不存在: {csv_file}")
        return 0

    df = pd.read_csv(csv_file)
    cursor = conn.cursor()

    imported = 0
    for _, row in df.iterrows():
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO income_statement
                (stock_code, report_date, report_type,
                 total_operating_revenue, operating_revenue, total_operating_cost,
                 operating_cost, sales_expense, administrative_expense, finance_expense,
                 operating_profit, total_profit, income_tax_expense, net_profit,
                 basic_eps, diluted_eps)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row['stock_code'],
                row.get('report_date', ''),
                row.get('report_type', 'annual'),
                row.get('total_operating_revenue'),
                row.get('operating_revenue'),
                row.get('total_operating_cost'),
                row.get('operating_cost'),
                row.get('sales_expense'),
                row.get('administrative_expense'),
                row.get('finance_expense'),
                row.get('operating_profit'),
                row.get('total_profit'),
                row.get('income_tax_expense'),
                row.get('net_profit'),
                row.get('basic_eps'),
                row.get('diluted_eps')
            ))
            imported += 1
        except Exception as e:
            pass  # 跳过无法导入的记录

    conn.commit()
    print(f"  导入完成: {imported} 条")
    return imported


def import_balance_sheet(conn):
    """导入资产负债表数据（759条）"""
    print("\n[4/7] 导入资产负债表数据...")
    csv_file = SOURCE_DIR / "balance_sheet_all.csv"

    if not csv_file.exists():
        print(f"  文件不存在: {csv_file}")
        return 0

    df = pd.read_csv(csv_file)
    cursor = conn.cursor()

    imported = 0
    for _, row in df.iterrows():
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO balance_sheet
                (stock_code, report_date, report_type,
                 current_assets, cash_equivalents, accounts_receivable, inventory,
                 non_current_assets, fixed_assets, intangible_assets,
                 current_liabilities, accounts_payable, short_term_borrowings,
                 non_current_liabilities, long_term_borrowings,
                 total_owner_equities, paid_in_capital, retained_earnings)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row['stock_code'],
                row.get('report_date', ''),
                row.get('report_type', 'annual'),
                row.get('current_assets'),
                row.get('cash_equivalents'),
                row.get('accounts_receivable'),
                row.get('inventory'),
                row.get('non_current_assets'),
                row.get('fixed_assets'),
                row.get('intangible_assets'),
                row.get('current_liabilities'),
                row.get('accounts_payable'),
                row.get('short_term_borrowings'),
                row.get('non_current_liabilities'),
                row.get('long_term_borrowings'),
                row.get('total_owner_equities'),
                row.get('paid_in_capital'),
                row.get('retained_earnings')
            ))
            imported += 1
        except Exception as e:
            pass  # 跳过无法导入的记录

    conn.commit()
    print(f"  导入完成: {imported} 条")
    return imported


def import_cash_flow_statement(conn):
    """导入现金流量表数据（722条）"""
    print("\n[5/7] 导入现金流量表数据...")
    csv_file = SOURCE_DIR / "cash_flow_statement_all.csv"

    if not csv_file.exists():
        print(f"  文件不存在: {csv_file}")
        return 0

    df = pd.read_csv(csv_file)
    cursor = conn.cursor()

    imported = 0
    for _, row in df.iterrows():
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO cash_flow_statement
                (stock_code, report_date, report_type,
                 net_cash_from_operating, net_cash_from_investing, net_cash_from_financing,
                 net_cash_increase, cash_at_beginning, cash_at_end)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row['stock_code'],
                row.get('report_date', ''),
                row.get('report_type', 'annual'),
                row.get('net_cash_from_operating'),
                row.get('net_cash_from_investing'),
                row.get('net_cash_from_financing'),
                row.get('net_cash_increase'),
                row.get('cash_at_beginning'),
                row.get('cash_at_end')
            ))
            imported += 1
        except Exception as e:
            pass  # 跳过无法导入的记录

    conn.commit()
    print(f"  导入完成: {imported} 条")
    return imported


def import_dividend_history(conn):
    """导入分红历史数据（18条）"""
    print("\n[6/7] 导入分红历史数据...")
    csv_file = SOURCE_DIR / "dividend_history_all.csv"

    if not csv_file.exists():
        print(f"  文件不存在: {csv_file}")
        return 0

    df = pd.read_csv(csv_file)
    cursor = conn.cursor()

    imported = 0
    for _, row in df.iterrows():
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO dividend_history
                (stock_code, dividend_year, cash_dividend, bonus_share_ratio,
                 capital_reserve_ratio, record_date, ex_dividend_date,
                 payout_date, dividend_per_share, announcement_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row['stock_code'],
                row.get('dividend_year', ''),
                row.get('cash_dividend'),
                row.get('bonus_share_ratio'),
                row.get('capital_reserve_ratio'),
                row.get('record_date'),
                row.get('ex_dividend_date'),
                row.get('payout_date'),
                row.get('dividend_per_share'),
                row.get('announcement_date')
            ))
            imported += 1
        except Exception as e:
            pass  # 跳过无法导入的记录

    conn.commit()
    print(f"  导入完成: {imported} 条")
    return imported


def import_quarterly_data(conn):
    """导入季度数据（766条）"""
    print("\n[7/7] 导入季度数据...")
    csv_file = SOURCE_DIR / "quarterly_data_all.csv"

    if not csv_file.exists():
        print(f"  文件不存在: {csv_file}")
        return 0

    df = pd.read_csv(csv_file)
    cursor = conn.cursor()

    imported = 0
    for _, row in df.iterrows():
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO quarterly_data
                (stock_code, year, quarter, revenue, net_profit, operating_cash_flow)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                row['stock_code'],
                row.get('year'),
                row.get('quarter'),
                row.get('revenue'),
                row.get('net_profit'),
                row.get('operating_cash_flow')
            ))
            imported += 1
        except Exception as e:
            pass  # 跳过无法导入的记录

    conn.commit()
    print(f"  导入完成: {imported} 条")
    return imported


def main():
    """主函数"""
    print("=" * 60)
    print("完整数据导入 - 导入全部16,211条数据")
    print("=" * 60)

    # 连接数据库
    conn = sqlite3.connect(TARGET_DB)

    # 导入各类数据
    results = {
        '股价数据': import_stock_prices(conn),
        '财务指标': import_financial_indicators(conn),
        '利润表': import_income_statement(conn),
        '资产负债表': import_balance_sheet(conn),
        '现金流量表': import_cash_flow_statement(conn),
        '分红历史': import_dividend_history(conn),
        '季度数据': import_quarterly_data(conn)
    }

    conn.close()

    # 统计结果
    print("\n" + "=" * 60)
    print("导入完成！")
    print("=" * 60)

    total = sum(results.values())
    for name, count in results.items():
        print(f"  {name:15s}: {count:>6} 条")
    print(f"  {'-'*15}  {'-'*8}")
    print(f"  {'总计':>13s}: {total:>6} 条")

    print(f"\n数据库位置: {TARGET_DB}")
    print("=" * 60)


if __name__ == "__main__":
    main()
