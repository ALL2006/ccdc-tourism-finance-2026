"""
数据库初始化脚本

创建SQLite数据库及其所需的表结构。

数据库表：
1. companies - 公司信息表
2. financial_data - 财务数据表（年度/季度）
3. quarterly_data - 季度数据表（用于分析淡旺季）

使用方法：
    python scripts/init_db.py
"""

import sqlite3
import os
from pathlib import Path


def init_database(db_path: str = "data/database/tourism_finance.db") -> bool:
    """
    初始化SQLite数据库

    创建数据库文件并创建所有必需的表。

    Args:
        db_path: 数据库文件路径（默认：data/database/tourism_finance.db）

    Returns:
        bool: 初始化成功返回True，失败返回False

    Example:
        >>> init_database()
        Database initialized successfully!
        True
    """
    try:
        # 确保数据库目录存在
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        # 连接数据库（如果不存在会自动创建）
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 创建公司表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL UNIQUE,
                company_name TEXT NOT NULL,
                company_type TEXT,
                listing_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 创建财务数据表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS financial_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                report_date TEXT NOT NULL,
                report_type TEXT NOT NULL,
                total_assets REAL,
                total_liabilities REAL,
                equity REAL,
                revenue REAL,
                net_profit REAL,
                gross_profit_margin REAL,
                operating_cash_flow REAL,
                roe REAL,
                roa REAL,
                debt_to_asset_ratio REAL,
                current_ratio REAL,
                UNIQUE(stock_code, report_date, report_type),
                FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
            )
        """)

        # 创建季度数据表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quarterly_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                year INTEGER NOT NULL,
                quarter INTEGER NOT NULL,
                revenue REAL,
                net_profit REAL,
                operating_cash_flow REAL,
                UNIQUE(stock_code, year, quarter),
                FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
            )
        """)

        # 创建索引以提高查询性能
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_financial_stock_date
            ON financial_data(stock_code, report_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_quarterly_stock_year
            ON quarterly_data(stock_code, year)
        """)

        conn.commit()
        conn.close()

        print(f"Database initialized successfully at: {db_path}")
        print(f"Created tables: companies, financial_data, quarterly_data")
        return True

    except Exception as e:
        print(f"Error initializing database: {e}")
        return False


def drop_database(db_path: str = "data/database/tourism_finance.db") -> bool:
    """
    删除数据库文件（谨慎使用！）

    Args:
        db_path: 数据库文件路径

    Returns:
        bool: 删除成功返回True，失败返回False
    """
    try:
        if os.path.exists(db_path):
            os.remove(db_path)
            print(f"Database deleted: {db_path}")
            return True
        else:
            print(f"Database not found: {db_path}")
            return False
    except Exception as e:
        print(f"Error deleting database: {e}")
        return False


def reset_database(db_path: str = "data/database/tourism_finance.db") -> bool:
    """
    重置数据库（删除并重新创建）

    Args:
        db_path: 数据库文件路径

    Returns:
        bool: 重置成功返回True，失败返回False
    """
    print("Resetting database...")
    drop_database(db_path)
    return init_database(db_path)


def main():
    """
    主函数

    提供命令行交互界面，支持：
    1. 初始化数据库
    2. 重置数据库
    3. 删除数据库
    """
    import sys

    db_path = "data/database/tourism_finance.db"

    # 检查命令行参数
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        if command == "reset":
            reset_database(db_path)
        elif command == "drop":
            drop_database(db_path)
        elif command == "init":
            init_database(db_path)
        else:
            print(f"Unknown command: {command}")
            print("Usage: python init_db.py [init|reset|drop]")
    else:
        # 默认行为：初始化数据库
        init_database(db_path)


if __name__ == "__main__":
    main()
