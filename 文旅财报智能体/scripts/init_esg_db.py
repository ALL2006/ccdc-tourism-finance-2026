"""
ESG数据表初始化脚本

创建ESG相关的数据库表结构：
1. esg_data - ESG数据表（环境、社会、治理三个维度）
2. esg_benchmarks - ESG行业基准表

使用方法：
    python scripts/init_esg_db.py
"""

import sqlite3
import os
from pathlib import Path


def init_esg_tables(db_path: str = "data/database/tourism_finance.db") -> bool:
    """
    初始化ESG数据表

    Args:
        db_path: 数据库文件路径

    Returns:
        bool: 初始化成功返回True，失败返回False
    """
    try:
        # 确保数据库目录存在
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 创建ESG数据表（修复后）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS esg_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                year INTEGER NOT NULL,
                report_date TEXT,

                -- 数据版本和质量字段
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now')),
                data_quality_score REAL DEFAULT 0,
                data_source_version TEXT DEFAULT '1.0',

                -- 环境维度 (0-100分)
                carbon_emissions REAL,
                environmental_investment REAL,
                penalty_count INTEGER DEFAULT 0,
                green_patents INTEGER DEFAULT 0,
                energy_consumption REAL,
                renewable_energy_ratio REAL,

                -- 社会维度 (0-100分)
                employee_count INTEGER,
                social_security_ratio REAL,
                customer_satisfaction REAL,
                community_investment REAL,
                employee_training_hours REAL,
                gender_diversity REAL,

                -- 治理维度 (0-100分)
                independent_directors INTEGER,
                board_size INTEGER,
                board_diversity REAL,
                related_transactions REAL,
                audit_opinion TEXT,
                executive_turnover REAL,

                FOREIGN KEY (stock_code) REFERENCES companies(stock_code),
                UNIQUE(stock_code, year)
            )
        """)

        # 创建ESG行业基准表（修复后）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS esg_benchmarks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                industry TEXT NOT NULL,
                year INTEGER NOT NULL,
                e_avg REAL,
                s_avg REAL,
                g_avg REAL,
                sample_size INTEGER,
                data_source TEXT,
                updated_at TEXT DEFAULT (datetime('now')),
                UNIQUE(industry, year)
            )
        """)

        # 创建索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_esg_stock_year
            ON esg_data(stock_code, year)
        """)

        conn.commit()
        conn.close()

        print(f"ESG tables initialized successfully at: {db_path}")
        print("Created tables: esg_data, esg_benchmarks")
        return True

    except Exception as e:
        print(f"Error initializing ESG tables: {e}")
        return False


def insert_sample_benchmarks(db_path: str = "data/database/tourism_finance.db") -> bool:
    """
    插入ESG行业基准样本数据

    Args:
        db_path: 数据库文件路径

    Returns:
        bool: 插入成功返回True，失败返回False
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 文旅行业ESG基准数据（2023-2025年）
        benchmarks = [
            ("文旅", 2023, 52.3, 58.1, 61.5, 42, "联合资信《2023年旅游行业ESG报告》"),
            ("文旅", 2024, 55.8, 60.2, 63.0, 42, "联合资信《2024年旅游行业ESG报告》"),
            ("文旅", 2025, 58.2, 62.5, 64.8, 42, "联合资信《2025年旅游行业ESG展望》"),
        ]

        cursor.executemany("""
            INSERT OR REPLACE INTO esg_benchmarks
            (industry, year, e_avg, s_avg, g_avg, sample_size, data_source)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, benchmarks)

        conn.commit()
        conn.close()

        print("ESG benchmark data inserted successfully")
        return True

    except Exception as e:
        print(f"Error inserting benchmark data: {e}")
        return False


def main():
    """主函数"""
    import sys

    db_path = "data/database/tourism_finance.db"

    # 检查命令行参数
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        if command == "benchmark":
            insert_sample_benchmarks(db_path)
            return
        elif command == "all":
            init_esg_tables(db_path)
            insert_sample_benchmarks(db_path)
            return
        else:
            print(f"Unknown command: {command}")
            print("Usage: python init_esg_db.py [all|benchmark]")
            return

    # 默认行为：初始化表
    init_esg_tables(db_path)


if __name__ == "__main__":
    main()
