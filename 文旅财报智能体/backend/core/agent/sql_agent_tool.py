"""
智能SQL查询工具

直接使用pandas和SQL进行复杂查询，避免LangChain的依赖问题。

集成缓存功能，优化查询性能。
"""

import os
import sqlite3
import pandas as pd
from typing import Dict, Any, Optional
from pathlib import Path


# 导入缓存装饰器
try:
    from core.cache import cached
    HAS_CACHE = True
except ImportError:
    # 缓存功能可选，不可用时降级
    HAS_CACHE = False
    def cached(ttl: int = 300, value_type: str = "json"):
        """装饰器降级版本"""
        def decorator(func):
            return func
        return decorator


class SmartSQLQuery:
    """
    智能SQL查询工具

    使用自然语言处理和SQL模板进行复杂的数据查询。
    """

    def __init__(self, db_path: str = None):
        """初始化查询工具"""
        if db_path is None:
            try:
                from data.config import get_db_path
                db_path = get_db_path()
            except:
                db_path = "data/database/tourism_finance.db"

        self.db_path = db_path

    def _execute_query(self, sql: str) -> pd.DataFrame:
        """执行SQL查询"""
        conn = sqlite3.connect(self.db_path)
        try:
            df = pd.read_sql_query(sql, conn)
            return df
        finally:
            conn.close()

    def _format_number(self, num, decimals=0):
        """格式化数字"""
        if pd.isna(num):
            return "N/A"
        try:
            if decimals == 0:
                return f"{num:,.0f}"
            else:
                return f"{num:,.{decimals}f}"
        except:
            return str(num)

    @cached(ttl=600)  # 缓存10分钟
    def query_company_revenue_by_year(self, company_name: str, year: int) -> str:
        """
        查询指定公司指定年份的营收

        Args:
            company_name: 公司名称
            year: 年份

        Returns:
            str: 查询结果
        """
        # 获取股票代码
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT stock_code FROM companies WHERE company_name LIKE ?", (f"%{company_name}%",))
        result = cursor.fetchone()
        conn.close()

        if not result:
            return f"未找到公司：{company_name}"

        stock_code = result[0]

        # 查询该年份的营收数据
        sql = f"""
        SELECT c.company_name, c.stock_code, f.report_date, f.revenue
        FROM financial_data f
        JOIN companies c ON f.stock_code = c.stock_code
        WHERE f.stock_code = '{stock_code}'
        AND f.report_date LIKE '%{year}%'
        AND f.report_type = 'annual'
        AND f.revenue IS NOT NULL
        ORDER BY f.report_date DESC
        LIMIT 1
        """

        df = self._execute_query(sql)

        if df.empty:
            return f"未找到{company_name}在{year}年的营收数据"

        row = df.iloc[0]
        output = f"## {row['company_name']} {year}年营收\n\n"
        output += f"股票代码：{row['stock_code']}\n"
        output += f"报告期：{row['report_date']}\n"
        output += f"营收金额：**{self._format_number(row['revenue'])}元**"

        return output

    @cached(ttl=600)  # 缓存10分钟
    def query_revenue_comparison(self, company_name: str, year1: int, year2: int) -> str:
        """
        查询公司两年营收对比

        Args:
            company_name: 公司名称
            year1: 第一年
            year2: 第二年

        Returns:
            str: 对比结果
        """
        # 获取股票代码
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT stock_code FROM companies WHERE company_name LIKE ?", (f"%{company_name}%",))
        result = cursor.fetchone()
        conn.close()

        if not result:
            return f"未找到公司：{company_name}"

        stock_code = result[0]

        # 查询两年的营收数据
        sql = f"""
        SELECT stock_code, report_date, revenue
        FROM financial_data
        WHERE stock_code = '{stock_code}'
        AND report_type = 'annual'
        AND (report_date LIKE '%{year1}%' OR report_date LIKE '%{year2}%')
        ORDER BY report_date
        """

        df = self._execute_query(sql)

        if df.empty:
            return f"未找到{company_name}在{year1}年或{year2}年的营收数据"

        output = f"## {company_name} 营收对比\n\n"

        # 分别获取两年数据
        year1_data = df[df['report_date'].str.contains(str(year1))]
        year2_data = df[df['report_date'].str.contains(str(year2))]

        if not year1_data.empty:
            revenue1 = year1_data.iloc[0]['revenue']
            output += f"**{year1}年营收**：{self._format_number(revenue1)}元\n"
        else:
            output += f"**{year1}年营收**：暂无数据\n"
            revenue1 = None

        if not year2_data.empty:
            revenue2 = year2_data.iloc[0]['revenue']
            output += f"**{year2}年营收**：{self._format_number(revenue2)}元\n"
        else:
            output += f"**{year2}年营收**：暂无数据\n"
            revenue2 = None

        # 计算增长率
        if revenue1 and revenue2 and revenue1 != 0:
            growth_rate = ((revenue2 - revenue1) / abs(revenue1)) * 100
            output += f"\n**同比增长**：{growth_rate:+.2f}%"

            if growth_rate > 0:
                output += f" 📈 增长"
            elif growth_rate < 0:
                output += f" 📉 下降"

        return output

    @cached(ttl=300)  # 缓存5分钟
    def query_top_revenue(self, limit: int = 5, year: Optional[int] = None) -> str:
        """
        查询营收最高的公司

        Args:
            limit: 返回数量
            year: 年份（可选）

        Returns:
            str: 查询结果
        """
        year_filter = f"AND report_date LIKE '%{year}%'" if year else ""

        sql = f"""
        SELECT c.stock_code, c.company_name, f.report_date, f.revenue
        FROM financial_data f
        JOIN companies c ON f.stock_code = c.stock_code
        WHERE f.report_type = 'annual'
        AND f.revenue IS NOT NULL
        {year_filter}
        ORDER BY f.revenue DESC
        LIMIT {limit}
        """

        df = self._execute_query(sql)

        if df.empty:
            return f"未找到营收数据"

        output = f"## 营收排名 Top {limit}\n\n"
        output += "| 排名 | 公司 | 股票代码 | 报告期 | 营收（元） |\n"
        output += "|------|------|----------|--------|------------|\n"

        for idx, row in df.iterrows():
            output += f"| {idx+1} | {row['company_name']} | {row['stock_code']} | {row['report_date']} | {self._format_number(row['revenue'])} |\n"

        return output

    @cached(ttl=300)  # 缓存5分钟
    def query_growth_companies(self, threshold: float = 20, metric: str = "revenue") -> str:
        """
        查询增长率超过阈值的公司

        Args:
            threshold: 增长率阈值（百分比）
            metric: 指标（revenue或profit）

        Returns:
            str: 查询结果
        """
        metric_field = "revenue" if metric == "revenue" else "net_profit"
        metric_name = "营收" if metric == "revenue" else "净利润"

        # 优化的SQL：使用ROW_NUMBER()获取每家公司每年的最后一条记录（年度报告）
        sql = f"""
        WITH ranked_2024 AS (
            SELECT
                c.stock_code,
                c.company_name,
                f.{metric_field} as value_2024,
                ROW_NUMBER() OVER (PARTITION BY c.stock_code ORDER BY f.report_date DESC) as rn
            FROM financial_data f
            JOIN companies c ON f.stock_code = c.stock_code
            WHERE f.report_date LIKE '2024%'
            AND f.report_type = 'annual'
            AND f.{metric_field} IS NOT NULL
            AND f.{metric_field} > 0
        ),
        ranked_2023 AS (
            SELECT
                c.stock_code,
                f.{metric_field} as value_2023,
                ROW_NUMBER() OVER (PARTITION BY c.stock_code ORDER BY f.report_date DESC) as rn
            FROM financial_data f
            JOIN companies c ON f.stock_code = c.stock_code
            WHERE f.report_date LIKE '2023%'
            AND f.report_type = 'annual'
            AND f.{metric_field} IS NOT NULL
            AND f.{metric_field} > 0
        )
        SELECT
            r2024.company_name,
            r2024.stock_code,
            r2023.value_2023,
            r2024.value_2024,
            ((r2024.value_2024 - r2023.value_2023) / ABS(r2023.value_2023)) * 100 as growth_rate
        FROM ranked_2024 r2024
        JOIN ranked_2023 r2023 ON r2024.stock_code = r2023.stock_code
        WHERE r2024.rn = 1 AND r2023.rn = 1
        ORDER BY growth_rate DESC
        """

        df = self._execute_query(sql)

        if df.empty:
            return f"未找到{metric_name}增长数据"

        # 筛选超过阈值的公司
        df = df[df['growth_rate'] > threshold]

        if df.empty:
            return f"未找到{metric_name}增长率超过{threshold}%的公司"

        output = f"## {metric_name}增长率超过{threshold}%的公司\n\n"
        output += f"| 公司 | 股票代码 | 2023年{metric_name}（元） | 2024年{metric_name}（元） | 增长率 |\n"
        output += f"|------|----------|---------------------|---------------------|--------|\n"

        for _, row in df.iterrows():
            output += f"| {row['company_name']} | {row['stock_code']} | {self._format_number(row['value_2023'])} | {self._format_number(row['value_2024'])} | {row['growth_rate']:+.2f}% |\n"

        return output


# 全局单例
_smart_query: SmartSQLQuery = None


def get_smart_query() -> SmartSQLQuery:
    """获取智能查询工具单例"""
    global _smart_query
    if _smart_query is None:
        _smart_query = SmartSQLQuery()
    return _smart_query
