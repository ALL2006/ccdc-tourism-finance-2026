"""
扩展数据库初始化脚本

为现有数据库添加新的表结构，用于存储更多类型的财务数据。

新增表：
1. stock_prices - 股票行情数据
2. balance_sheet - 资产负债表
3. income_statement - 利润表
4. cash_flow_statement - 现金流量表
5. financial_indicators - 财务分析指标
6. dividend_history - 分红送股历史

使用方法：
    python scripts/init_extended_db.py
"""

import sqlite3
import sys
import io
from pathlib import Path

# 设置stdout编码为UTF-8，避免Windows GBK编码问题
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def init_extended_tables(db_path: str = "data/database/tourism_finance.db") -> bool:
    """
    初始化扩展数据库表

    在现有数据库基础上添加新表。

    Args:
        db_path: 数据库文件路径（默认：data/database/tourism_finance.db）

    Returns:
        bool: 初始化成功返回True，失败返回False
    """
    try:
        # 检查数据库文件是否存在
        if not Path(db_path).exists():
            print(f"[WARN] 数据库不存在: {db_path}")
            print("[INFO] 请先运行 python scripts/init_db.py 创建基础数据库")
            return False

        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 1. 创建股票行情表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                trade_date TEXT NOT NULL,
                open_price REAL,
                high_price REAL,
                low_price REAL,
                close_price REAL,
                volume REAL,
                amount REAL,
                amplitude REAL,
                change_pct REAL,
                change_amount REAL,
                turnover REAL,
                UNIQUE(stock_code, trade_date),
                FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
            )
        """)

        # 2. 创建资产负债表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS balance_sheet (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                report_date TEXT NOT NULL,
                report_type TEXT NOT NULL,

                -- 流动资产
                current_assets REAL,
                cash_equivalents REAL,
                accounts_receivable REAL,
                inventory REAL,
                other_current_assets REAL,

                -- 非流动资产
                non_current_assets REAL,
                fixed_assets REAL,
                intangible_assets REAL,
                goodwill REAL,
                long_term_investments REAL,

                -- 流动负债
                current_liabilities REAL,
                accounts_payable REAL,
                short_term_borrowings REAL,

                -- 非流动负债
                non_current_liabilities REAL,
                long_term_borrowings REAL,

                -- 股东权益
                total_owner_equities REAL,
                paid_in_capital REAL,
                retained_earnings REAL,

                UNIQUE(stock_code, report_date, report_type),
                FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
            )
        """)

        # 3. 创建利润表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS income_statement (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                report_date TEXT NOT NULL,
                report_type TEXT NOT NULL,

                -- 收入
                total_operating_revenue REAL,
                operating_revenue REAL,

                -- 成本费用
                total_operating_cost REAL,
                operating_cost REAL,
                sales_expense REAL,
                administrative_expense REAL,
                finance_expense REAL,

                -- 利润
                operating_profit REAL,
                non_operating_income REAL,
                non_operating_expense REAL,
                total_profit REAL,
                income_tax_expense REAL,
                net_profit REAL,

                -- 每股数据
                basic_eps REAL,
                diluted_eps REAL,

                UNIQUE(stock_code, report_date, report_type),
                FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
            )
        """)

        # 4. 创建现金流量表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cash_flow_statement (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                report_date TEXT NOT NULL,
                report_type TEXT NOT NULL,

                -- 经营活动现金流
                cash_recev_from_operating REAL,
                cash_paid_to_operating REAL,
                net_cash_from_operating REAL,

                -- 投资活动现金流
                cash_recev_from_investing REAL,
                cash_paid_to_investing REAL,
                net_cash_from_investing REAL,

                -- 筹资活动现金流
                cash_recev_from_financing REAL,
                cash_paid_to_financing REAL,
                net_cash_from_financing REAL,

                -- 现金净增加
                net_cash_increase REAL,
                cash_at_beginning REAL,
                cash_at_end REAL,

                UNIQUE(stock_code, report_date, report_type),
                FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
            )
        """)

        # 5. 创建财务指标表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS financial_indicators (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                report_date TEXT NOT NULL,
                report_type TEXT NOT NULL,

                -- 盈利能力指标
                roe REAL,
                roa REAL,
                gross_profit_margin REAL,
                net_profit_margin REAL,

                -- 偿债能力指标
                debt_to_asset_ratio REAL,
                current_ratio REAL,
                quick_ratio REAL,
                equity_multiplier REAL,

                -- 营运能力指标
                inventory_turnover REAL,
                accounts_receivable_turnover REAL,
                total_asset_turnover REAL,

                -- 成长能力指标
                revenue_growth_rate REAL,
                profit_growth_rate REAL,
                total_asset_growth_rate REAL,

                -- 现金流指标
                operating_cash_flow_per_share REAL,
                free_cash_flow REAL,

                UNIQUE(stock_code, report_date, report_type),
                FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
            )
        """)

        # 6. 创建分红送股表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS dividend_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                dividend_year TEXT NOT NULL,

                -- 分红信息
                cash_dividend REAL,
                bonus_share_ratio REAL,
                capital_reserve_ratio REAL,

                -- 重要日期
                record_date TEXT,
                ex_dividend_date TEXT,
                payout_date TEXT,

                -- 其他信息
                dividend_per_share REAL,
                announcement_date TEXT,

                UNIQUE(stock_code, dividend_year),
                FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
            )
        """)

        # 创建索引以提高查询性能
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_stock_prices_stock_date
            ON stock_prices(stock_code, trade_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_balance_sheet_stock_date
            ON balance_sheet(stock_code, report_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_income_statement_stock_date
            ON income_statement(stock_code, report_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_cash_flow_stock_date
            ON cash_flow_statement(stock_code, report_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_financial_indicators_stock_date
            ON financial_indicators(stock_code, report_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_dividend_stock_year
            ON dividend_history(stock_code, dividend_year)
        """)

        conn.commit()
        conn.close()

        print(f"[OK] 扩展数据库表创建成功: {db_path}")
        print(f"[INFO] 新增表: stock_prices, balance_sheet, income_statement,")
        print(f"       cash_flow_statement, financial_indicators, dividend_history")
        return True

    except Exception as e:
        print(f"[ERROR] 创建扩展表失败: {e}")
        return False


def main():
    """主函数"""
    print("\n" + "="*60)
    print("  文旅财报智能体 - 扩展数据库初始化")
    print("="*60 + "\n")

    db_path = "data/database/tourism_finance.db"

    if init_extended_tables(db_path):
        print("\n[OK] 扩展表初始化完成!")
    else:
        print("\n[ERROR] 扩展表初始化失败!")


if __name__ == "__main__":
    main()
