"""
优化的数据库查询

预聚合常用查询，避免重复计算。
提供快速访问接口，提升查询性能。
"""

import sqlite3
from typing import List, Dict, Any, Optional
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime


class OptimizedQueries:
    """
    优化查询类

    功能：
    - 预聚合年度汇总数据
    - 快速获取公司快照
    - 优化排名查询
    """

    def __init__(self, db_path: str = None):
        """
        初始化优化查询

        Args:
            db_path: 数据库路径
        """
        if db_path is None:
            try:
                from data.config import get_db_path
                self.db_path = get_db_path()
            except:
                self.db_path = "data/database/tourism_finance.db"
        else:
            self.db_path = db_path

        self._ensure_indexes()
        self._create_aggregated_tables()

    def _ensure_indexes(self):
        """确保索引存在"""
        conn = sqlite3.connect(self.db_path)

        indexes = [
            ("idx_financial_stock_date",
             "CREATE INDEX IF NOT EXISTS idx_financial_stock_date ON financial_data(stock_code, report_date DESC)"),
            ("idx_financial_revenue",
             "CREATE INDEX IF NOT EXISTS idx_financial_revenue ON financial_data(revenue DESC) WHERE revenue IS NOT NULL"),
            ("idx_company_name",
             "CREATE INDEX IF NOT EXISTS idx_company_name ON companies(company_name COLLATE NOCASE)")
        ]

        for name, sql in indexes:
            try:
                conn.execute(sql)
            except Exception as e:
                print(f"[WARN] Failed to create index {name}: {e}")

        conn.commit()
        conn.close()

    def _create_aggregated_tables(self):
        """创建预聚合表"""
        conn = sqlite3.connect(self.db_path)

        # 年度汇总表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS annual_summary (
                stock_code TEXT,
                year INTEGER,
                revenue REAL,
                net_profit REAL,
                revenue_growth REAL,
                profit_growth REAL,
                roe REAL,
                gross_margin REAL,
                debt_ratio REAL,
                PRIMARY KEY (stock_code, year)
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_annual_year
            ON annual_summary(year DESC)
        """)

        # 公司最新数据快照
        conn.execute("""
            CREATE TABLE IF NOT EXISTS company_snapshot (
                stock_code TEXT PRIMARY KEY,
                company_name TEXT,
                latest_report_date TEXT,
                revenue REAL,
                net_profit REAL,
                health_score REAL,
                risk_level TEXT,
                last_updated TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    def refresh_annual_summary(self, year: int = None):
        """
        刷新年度汇总表

        Args:
            year: 指定年份（为空则重建所有年份）
        """
        conn = sqlite3.connect(self.db_path)

        if year:
            # 刷新指定年份
            conn.execute(f"""
                INSERT OR REPLACE INTO annual_summary
                SELECT
                    stock_code,
                    {year} as year,
                    MAX(revenue) as revenue,
                    MAX(net_profit) as net_profit,
                    NULL as revenue_growth,
                    NULL as profit_growth,
                    MAX(roe) as roe,
                    MAX(gross_profit_margin) as gross_margin,
                    MAX(debt_to_asset_ratio) as debt_ratio
                FROM financial_data
                WHERE report_date LIKE '{year}%'
                AND report_type = 'annual'
                GROUP BY stock_code
            """)
        else:
            # 重建所有年份数据
            conn.execute("""
                DELETE FROM annual_summary
            """)
            conn.execute("""
                INSERT INTO annual_summary
                SELECT DISTINCT
                    stock_code,
                    CAST(substr(report_date, 1, 4) as INTEGER) as year,
                    MAX(revenue) as revenue,
                    MAX(net_profit) as net_profit,
                    NULL as revenue_growth,
                    NULL as profit_growth,
                    MAX(roe) as roe,
                    MAX(gross_profit_margin) as gross_margin,
                    MAX(debt_to_asset_ratio) as debt_ratio
                FROM financial_data
                WHERE report_type = 'annual'
                GROUP BY stock_code, substr(report_date, 1, 4)
            """)

        conn.commit()
        conn.close()

    def refresh_company_snapshot(self):
        """刷新公司快照表"""
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            DELETE FROM company_snapshot
        """)

        # 计算增长率并插入快照
        conn.execute("""
            INSERT INTO company_snapshot
            SELECT
                latest.stock_code,
                c.company_name,
                latest.report_date,
                latest.revenue,
                latest.net_profit,
                latest.health_score,
                latest.risk_level,
                datetime('now')
            FROM (
                SELECT
                    f.stock_code,
                    f.revenue,
                    f.net_profit,
                    f.report_date
                FROM financial_data f
                WHERE f.report_type = 'annual'
                ORDER BY f.report_date DESC
                LIMIT 8
            ) latest
            JOIN companies c ON latest.stock_code = c.stock_code
        """)

        conn.commit()
        conn.close()

    def get_top_revenue_fast(self, limit: int = 5, year: int = None) -> List[Dict]:
        """
        快速获取营收排名（使用预聚合数据）

        Args:
            limit: 返回数量
            year: 年份（可选）

        Returns:
            公司列表
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        year_filter = f"AND year = {year}" if year else ""

        cursor = conn.execute(f"""
            SELECT c.*, a.revenue, a.year
            FROM annual_summary a
            JOIN companies c ON a.stock_code = c.stock_code
            WHERE a.revenue IS NOT NULL
            {year_filter}
            ORDER BY a.revenue DESC
            LIMIT ?
        """, (limit,))

        results = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return results

    def get_company_revenue_fast(self, stock_code: str, year: int) -> Optional[Dict]:
        """
        快速获取单公司单年营收

        Args:
            stock_code: 股票代码
            year: 年份

        Returns:
            公司数据字典或None
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        cursor = conn.execute("""
            SELECT revenue, net_profit, year
            FROM annual_summary
            WHERE stock_code = ? AND year = ?
        """, (stock_code, year))

        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    @staticmethod
    @contextmanager
    def get_connection():
        """获取数据库连接（上下文管理器）"""
        try:
            from data.config import get_db_path
            db_path = get_db_path()
        except:
            db_path = "data/database/tourism_finance.db"

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def get_cache_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息

        Returns:
            统计信息字典
        """
        from core.cache import get_cache_manager

        cache = get_cache_manager()
        return cache.get_stats()


# 便捷函数
def get_optimized_queries() -> OptimizedQueries:
    """获取优化查询实例"""
    return OptimizedQueries()
