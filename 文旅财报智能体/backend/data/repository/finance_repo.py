"""
财务数据仓库

提供对SQLite数据库的CRUD操作，作为数据访问层的统一接口。

功能：
1. 保存公司信息
2. 保存财务数据
3. 查询公司财务数据
4. 查询多家公司对比数据
5. 统计分析
"""

import sqlite3
from typing import List, Dict, Any, Optional
from pathlib import Path
from contextlib import contextmanager

# 导入统一配置
try:
    from data.config import get_db_path
except ImportError:
    # 配置模块不存在时的默认路径
    get_db_path = lambda: str(Path(__file__).parent.parent / 'backend' / 'data' / 'database' / 'tourism_finance.db')


@contextmanager
def get_db_connection(db_path: str = None):
    """
    获取数据库连接的上下文管理器

    Args:
        db_path: 数据库文件路径（可选，默认使用配置模块）

    Yields:
        sqlite3.Connection: 数据库连接对象
    """
    if db_path is None:
        db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # 使结果可以按列名访问
    try:
        yield conn
    finally:
        conn.close()


class FinanceRepository:
    """
    财务数据仓库类

    提供对财务数据的增删改查操作。

    Attributes:
        db_path: 数据库文件路径

    Example:
        >>> repo = FinanceRepository()
        >>> repo.save_company({"stock_code": "sh600054", "company_name": "黄山旅游", "type": "景点旅游"})
        >>> data = repo.get_company_data("sh600054")
    """

    def __init__(self, db_path: str = "data/database/tourism_finance.db"):
        """
        初始化数据仓库

        Args:
            db_path: 数据库文件路径（默认：data/database/tourism_finance.db）
        """
        if db_path is None:
            from data.config import get_db_path
            self.db_path = get_db_path()
        else:
            self.db_path = db_path
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

    def save_company(self, company: Dict[str, Any]) -> int:
        """
        保存公司信息

        Args:
            company: 公司信息字典，包含：
                - stock_code: 股票代码
                - company_name: 公司名称
                - type: 公司类型

        Returns:
            int: 插入的记录ID（如果记录已存在则返回0）

        Example:
            >>> repo = FinanceRepository()
            >>> repo.save_company({
            ...     "stock_code": "sh600054",
            ...     "company_name": "黄山旅游",
            ...     "type": "景点旅游"
            ... })
        """
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR IGNORE INTO companies
                (stock_code, company_name, company_type)
                VALUES (?, ?, ?)
            """, (company["stock_code"], company["company_name"], company.get("type")))
            conn.commit()
            return cursor.lastrowid

    def save_financial_data(self, data: Dict[str, Any]) -> int:
        """
        保存财务数据

        Args:
            data: 财务数据字典，包含：
                - stock_code: 股票代码
                - report_date: 报告期
                - report_type: 报告类型
                - 其他财务字段...

        Returns:
            int: 插入的记录ID

        Example:
            >>> repo = FinanceRepository()
            >>> repo.save_financial_data({
            ...     "stock_code": "sh600054",
            ...     "report_date": "2024-12-31",
            ...     "report_type": "annual",
            ...     "revenue": 1000000000
            ... })
        """
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO financial_data
                (stock_code, report_date, report_type, total_assets, total_liabilities, equity,
                 revenue, net_profit, gross_profit_margin, operating_cash_flow,
                 roe, roa, debt_to_asset_ratio, current_ratio)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["stock_code"],
                data.get("report_date", ""),
                data.get("report_type", "annual"),
                data.get("total_assets"),
                data.get("total_liabilities"),
                data.get("equity"),
                data.get("revenue"),
                data.get("net_profit"),
                data.get("gross_profit_margin"),
                data.get("operating_cash_flow"),
                data.get("roe"),
                data.get("roa"),
                data.get("debt_to_asset_ratio"),
                data.get("current_ratio")
            ))
            conn.commit()
            return cursor.lastrowid

    def save_quarterly_data(self, data: Dict[str, Any]) -> int:
        """
        保存季度数据

        Args:
            data: 季度数据字典，包含：
                - stock_code: 股票代码
                - year: 年份
                - quarter: 季度
                - revenue: 营业收入
                - net_profit: 净利润
                - operating_cash_flow: 经营现金流

        Returns:
            int: 插入的记录ID
        """
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO quarterly_data
                (stock_code, year, quarter, revenue, net_profit, operating_cash_flow)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                data["stock_code"],
                data["year"],
                data["quarter"],
                data.get("revenue"),
                data.get("net_profit"),
                data.get("operating_cash_flow")
            ))
            conn.commit()
            return cursor.lastrowid

    def get_company_data(
        self,
        stock_code: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        获取公司财务数据

        联合查询 financial_data、financial_indicators、income_statement、balance_sheet 表，
        获取完整的财务指标数据。

        Args:
            stock_code: 股票代码
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）

        Returns:
            List[Dict[str, Any]]: 财务数据列表，按日期降序排列

        Example:
            >>> repo = FinanceRepository()
            >>> data = repo.get_company_data("sh600054")
        """
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()

            # 联合查询多个表，获取完整财务数据
            query = """
                SELECT
                    fd.id,
                    fd.stock_code,
                    fd.report_date,
                    fd.report_type,
                    fd.total_assets,
                    fd.total_liabilities,
                    COALESCE(fd.owner_equities, bs.total_owner_equities) as equity,
                    fd.revenue,
                    fd.net_profit,
                    cf.net_cash_from_operating as operating_cash_flow,
                    -- 优先使用 financial_indicators 表的指标数据
                    COALESCE(fi.roe, fd.roe, 0) as roe,
                    COALESCE(fi.roa, fd.roa, 0) as roa,
                    COALESCE(fi.debt_to_asset_ratio, fd.debt_to_asset_ratio, 100) as debt_to_asset_ratio,
                    COALESCE(fi.current_ratio, fd.current_ratio, 0) as current_ratio,
                    COALESCE(fi.gross_profit_margin, fd.gross_profit_margin) as gross_profit_margin,
                    -- 补充从 financial_indicators 获取的其他指标
                    fi.net_profit_margin,
                    fi.quick_ratio,
                    fi.equity_multiplier,
                    fi.revenue_growth_rate,
                    fi.profit_growth_rate,
                    -- 从 income_statement 表获取营业成本，用于计算毛利率
                    ist.operating_cost
                FROM financial_data fd
                LEFT JOIN financial_indicators fi
                    ON fd.stock_code = fi.stock_code
                    AND fd.report_date = fi.report_date
                LEFT JOIN income_statement ist
                    ON fd.stock_code = ist.stock_code
                    AND fd.report_date = ist.report_date
                LEFT JOIN balance_sheet bs
                    ON fd.stock_code = bs.stock_code
                    AND fd.report_date = bs.report_date
                LEFT JOIN cash_flow_statement cf
                    ON fd.stock_code = cf.stock_code
                    AND fd.report_date = cf.report_date
                WHERE fd.stock_code = ?
            """
            params = [stock_code]

            if start_date:
                query += " AND fd.report_date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND fd.report_date <= ?"
                params.append(end_date)

            # 优先返回有完整财务数据的记录（report_type='Q'或'annual'）
            # 因为'quarter'类型的记录缺少total_assets、total_liabilities等关键字段
            query += """
                ORDER BY
                    CASE fd.report_type
                        WHEN 'Q' THEN 1      -- 优先：完整季度数据
                        WHEN 'annual' THEN 2 -- 其次：年报数据
                        ELSE 3               -- 最后：简化季度数据
                    END ASC,
                    fd.report_date DESC
            """

            cursor.execute(query, params)
            rows = cursor.fetchall()

            # 转换为字典列表，并进行必要的计算
            result = []
            for row in rows:
                row_dict = dict(row)

                # 如果没有股东权益，但有总资产和总负债，计算股东权益
                if row_dict.get('equity') is None:
                    total_assets = row_dict.get('total_assets')
                    total_liabilities = row_dict.get('total_liabilities')
                    if total_assets is not None and total_liabilities is not None:
                        row_dict['equity'] = total_assets - total_liabilities

                # 如果没有毛利率，但有营收和营业成本，计算毛利率
                if row_dict.get('gross_profit_margin') is None:
                    revenue = row_dict.get('revenue')
                    operating_cost = row_dict.get('operating_cost')
                    if revenue is not None and revenue > 0 and operating_cost is not None:
                        row_dict['gross_profit_margin'] = round(((revenue - operating_cost) / revenue) * 100, 2)

                result.append(row_dict)

            return result

    def get_all_companies(self) -> List[Dict[str, Any]]:
        """
        获取所有公司列表

        Returns:
            List[Dict[str, Any]]: 公司列表
        """
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM companies ORDER BY company_type, company_name")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_company_info(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """
        获取公司信息

        Args:
            stock_code: 股票代码

        Returns:
            Optional[Dict[str, Any]]: 公司信息，如果不存在则返回None
        """
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM companies WHERE stock_code = ?", (stock_code,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_comparison_data(
        self,
        stock_codes: List[str],
        year: Optional[int] = None
    ) -> Dict[str, Dict[str, Any]]:
        """
        获取多家公司对比数据

        Args:
            stock_codes: 股票代码列表
            year: 年份（可选，如2024）

        Returns:
            Dict[str, Dict[str, Any]]: 以股票代码为键的公司数据字典
        """
        result = {}
        for code in stock_codes:
            data = self.get_company_data(code)
            if year:
                # 筛选指定年份的数据
                data = [d for d in data if d["report_date"].startswith(str(year))]
            result[code] = data
        return result

    def get_latest_financial_data(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """
        获取公司最新财务数据

        Args:
            stock_code: 股票代码

        Returns:
            Optional[Dict[str, Any]]: 最新财务数据，如果不存在则返回None
        """
        data = self.get_company_data(stock_code)
        return data[0] if data else None

    def get_revenue_trend(
        self,
        stock_code: str,
        years: int = 5
    ) -> List[Dict[str, Any]]:
        """
        获取营收趋势数据

        Args:
            stock_code: 股票代码
            years: 获取最近几年的数据

        Returns:
            List[Dict[str, Any]]: 营收趋势数据
        """
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT report_date, revenue
                FROM financial_data
                WHERE stock_code = ? AND report_type = 'annual'
                ORDER BY report_date DESC
                LIMIT ?
            """, (stock_code, years))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    # ========== 扩展数据存储方法 ==========

    def save_stock_prices(self, data_list: List[Dict[str, Any]]) -> int:
        """
        批量保存股票行情数据

        Args:
            data_list: 行情数据列表

        Returns:
            int: 插入的记录数量
        """
        if not data_list:
            return 0

        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            count = 0
            for data in data_list:
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO stock_prices
                        (stock_code, trade_date, open_price, high_price, low_price, close_price,
                         volume, amount, amplitude, change_pct, change_amount, turnover)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        data["stock_code"],
                        data.get("trade_date") or data.get("日期"),
                        data.get("open_price") or data.get("开盘"),
                        data.get("high_price") or data.get("最高"),
                        data.get("low_price") or data.get("最低"),
                        data.get("close_price") or data.get("收盘"),
                        data.get("volume") or data.get("成交量"),
                        data.get("amount") or data.get("成交额"),
                        data.get("amplitude") or data.get("振幅"),
                        data.get("change_pct") or data.get("涨跌幅"),
                        data.get("change_amount") or data.get("涨跌额"),
                        data.get("turnover") or data.get("换手率")
                    ))
                    count += 1
                except Exception as e:
                    print(f"[WARN] 保存行情数据失败: {e}")
            conn.commit()
            return count

    def save_balance_sheet(self, data: Dict[str, Any]) -> int:
        """保存资产负债表数据"""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO balance_sheet
                (stock_code, report_date, report_type,
                 current_assets, cash_equivalents, accounts_receivable, inventory,
                 non_current_assets, fixed_assets, intangible_assets,
                 current_liabilities, accounts_payable, short_term_borrowings,
                 non_current_liabilities, long_term_borrowings,
                 total_owner_equities, paid_in_capital, retained_earnings)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["stock_code"], data.get("report_date", ""), data.get("report_type", "annual"),
                data.get("current_assets"), data.get("cash_equivalents"),
                data.get("accounts_receivable"), data.get("inventory"),
                data.get("non_current_assets"), data.get("fixed_assets"),
                data.get("intangible_assets"), data.get("current_liabilities"),
                data.get("accounts_payable"), data.get("short_term_borrowings"),
                data.get("non_current_liabilities"), data.get("long_term_borrowings"),
                data.get("total_owner_equities"), data.get("paid_in_capital"),
                data.get("retained_earnings")
            ))
            conn.commit()
            return cursor.lastrowid

    def save_income_statement(self, data: Dict[str, Any]) -> int:
        """保存利润表数据"""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO income_statement
                (stock_code, report_date, report_type,
                 total_operating_revenue, operating_revenue, total_operating_cost,
                 operating_cost, sales_expense, administrative_expense, finance_expense,
                 operating_profit, total_profit, income_tax_expense, net_profit,
                 basic_eps, diluted_eps)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["stock_code"], data.get("report_date", ""), data.get("report_type", "annual"),
                data.get("total_operating_revenue"), data.get("operating_revenue"),
                data.get("total_operating_cost"), data.get("operating_cost"),
                data.get("sales_expense"), data.get("administrative_expense"),
                data.get("finance_expense"), data.get("operating_profit"),
                data.get("total_profit"), data.get("income_tax_expense"),
                data.get("net_profit"), data.get("basic_eps"), data.get("diluted_eps")
            ))
            conn.commit()
            return cursor.lastrowid

    def save_cash_flow_statement(self, data: Dict[str, Any]) -> int:
        """保存现金流量表数据"""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO cash_flow_statement
                (stock_code, report_date, report_type,
                 net_cash_from_operating, net_cash_from_investing, net_cash_from_financing,
                 net_cash_increase, cash_at_beginning, cash_at_end)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["stock_code"], data.get("report_date", ""), data.get("report_type", "annual"),
                data.get("net_cash_from_operating"), data.get("net_cash_from_investing"),
                data.get("net_cash_from_financing"), data.get("net_cash_increase"),
                data.get("cash_at_beginning"), data.get("cash_at_end")
            ))
            conn.commit()
            return cursor.lastrowid

    def save_dividend(self, data: Dict[str, Any]) -> int:
        """保存分红送股数据"""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO dividend_history
                (stock_code, dividend_year, cash_dividend, bonus_share_ratio,
                 capital_reserve_ratio, record_date, ex_dividend_date,
                 payout_date, dividend_per_share, announcement_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["stock_code"], data.get("dividend_year", ""), data.get("cash_dividend"),
                data.get("bonus_share_ratio"), data.get("capital_reserve_ratio"),
                data.get("record_date"), data.get("ex_dividend_date"),
                data.get("payout_date"), data.get("dividend_per_share"),
                data.get("announcement_date")
            ))
            conn.commit()
            return cursor.lastrowid

    # ========== 新增：批量保存方法 ==========

    def batch_save_balance_sheet(self, data_list: List[Dict[str, Any]]) -> int:
        """
        批量保存资产负债表数据

        Args:
            data_list: 资产负债表数据列表

        Returns:
            int: 成功插入的记录数量
        """
        if not data_list:
            return 0

        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            count = 0
            for data in data_list:
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO balance_sheet
                        (stock_code, report_date, report_type,
                         current_assets, cash_equivalents, accounts_receivable, inventory,
                         non_current_assets, fixed_assets, intangible_assets,
                         current_liabilities, accounts_payable,
                         non_current_liabilities,
                         total_owner_equities, paid_in_capital, retained_earnings)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        data["stock_code"], data.get("report_date", ""), data.get("report_type", "annual"),
                        data.get("current_assets"), data.get("cash_equivalents"),
                        data.get("accounts_receivable"), data.get("inventory"),
                        data.get("non_current_assets"), data.get("fixed_assets"),
                        data.get("intangible_assets"), data.get("current_liabilities"),
                        data.get("accounts_payable"),
                        data.get("non_current_liabilities"),
                        data.get("total_owner_equities"), data.get("paid_in_capital"),
                        data.get("retained_earnings")
                    ))
                    count += 1
                except Exception as e:
                    print(f"[WARN] 保存资产负债表数据失败: {e}")
            conn.commit()
            return count

    def batch_save_income_statement(self, data_list: List[Dict[str, Any]]) -> int:
        """
        批量保存利润表数据

        Args:
            data_list: 利润表数据列表

        Returns:
            int: 成功插入的记录数量
        """
        if not data_list:
            return 0

        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            count = 0
            for data in data_list:
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO income_statement
                        (stock_code, report_date, report_type,
                         total_operating_revenue, operating_revenue, total_operating_cost,
                         operating_cost, sales_expense, administrative_expense, finance_expense,
                         operating_profit, total_profit, income_tax_expense, net_profit,
                         basic_eps, diluted_eps)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        data["stock_code"], data.get("report_date", ""), data.get("report_type", "annual"),
                        data.get("total_operating_revenue"), data.get("operating_revenue"),
                        data.get("total_operating_cost"), data.get("operating_cost"),
                        data.get("sales_expense"), data.get("administrative_expense"),
                        data.get("finance_expense"), data.get("operating_profit"),
                        data.get("total_profit"), data.get("income_tax_expense"),
                        data.get("net_profit"), data.get("basic_eps"), data.get("diluted_eps")
                    ))
                    count += 1
                except Exception as e:
                    print(f"[WARN] 保存利润表数据失败: {e}")
            conn.commit()
            return count

    def batch_save_cash_flow_statement(self, data_list: List[Dict[str, Any]]) -> int:
        """
        批量保存现金流量表数据

        Args:
            data_list: 现金流量表数据列表

        Returns:
            int: 成功插入的记录数量
        """
        if not data_list:
            return 0

        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            count = 0
            for data in data_list:
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO cash_flow_statement
                        (stock_code, report_date, report_type,
                         net_cash_from_operating, net_cash_from_investing, net_cash_from_financing,
                         net_cash_increase, cash_at_beginning, cash_at_end)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        data["stock_code"], data.get("report_date", ""), data.get("report_type", "annual"),
                        data.get("net_cash_from_operating"), data.get("net_cash_from_investing"),
                        data.get("net_cash_from_financing"), data.get("net_cash_increase"),
                        data.get("cash_at_beginning"), data.get("cash_at_end")
                    ))
                    count += 1
                except Exception as e:
                    print(f"[WARN] 保存现金流量表数据失败: {e}")
            conn.commit()
            return count

    def batch_save_financial_indicators(self, data_list: List[Dict[str, Any]]) -> int:
        """
        批量保存财务指标数据

        Args:
            data_list: 财务指标数据列表

        Returns:
            int: 成功插入的记录数量
        """
        if not data_list:
            return 0

        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            count = 0
            for data in data_list:
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO financial_indicators
                        (stock_code, report_date, report_type,
                         roe, roa, gross_profit_margin, net_profit_margin,
                         debt_to_asset_ratio, current_ratio, quick_ratio,
                         revenue_growth_rate, profit_growth_rate)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        data["stock_code"], data.get("report_date", ""), data.get("report_type", "annual"),
                        data.get("roe"), data.get("roa"), data.get("gross_profit_margin"),
                        data.get("net_profit_margin"), data.get("debt_to_asset_ratio"),
                        data.get("current_ratio"), data.get("quick_ratio"),
                        data.get("revenue_growth_rate"), data.get("profit_growth_rate")
                    ))
                    count += 1
                except Exception as e:
                    print(f"[WARN] 保存财务指标数据失败: {e}")
            conn.commit()
            return count

    # ========== 扩展数据查询方法 ==========

    def get_stock_prices(
        self,
        stock_code: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """获取股票行情数据"""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()

            query = "SELECT * FROM stock_prices WHERE stock_code = ?"
            params = [stock_code]

            if start_date:
                query += " AND trade_date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND trade_date <= ?"
                params.append(end_date)

            query += " ORDER BY trade_date DESC"
            if limit:
                query += " LIMIT ?"
                params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_balance_sheet(self, stock_code: str, years: int = 5) -> List[Dict[str, Any]]:
        """获取资产负债表数据"""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM balance_sheet
                WHERE stock_code = ?
                ORDER BY report_date DESC
                LIMIT ?
            """, (stock_code, years))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_financial_indicators(self, stock_code: str, years: int = 5) -> List[Dict[str, Any]]:
        """获取财务指标数据"""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM financial_indicators
                WHERE stock_code = ?
                ORDER BY report_date DESC
                LIMIT ?
            """, (stock_code, years))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_dividend_history(self, stock_code: str) -> List[Dict[str, Any]]:
        """获取分红历史"""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM dividend_history
                WHERE stock_code = ?
                ORDER BY dividend_year DESC
            """, (stock_code,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_quarterly_data(
        self,
        stock_code: str,
        years: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        获取季度财务数据

        Args:
            stock_code: 股票代码
            years: 获取最近几年的数据（可选，默认全部）

        Returns:
            List[Dict[str, Any]]: 季度数据列表，按年份和季度降序排列
        """
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()

            query = "SELECT * FROM quarterly_data WHERE stock_code = ?"
            params = [stock_code]

            query += " ORDER BY year DESC, quarter DESC"

            if years:
                query += " LIMIT ?"
                params.append(years * 4)  # 每年4个季度

            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_data_summary(self) -> Dict[str, int]:
        """获取数据库数据概览"""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            summary = {}

            tables = ["companies", "financial_data", "stock_prices",
                     "balance_sheet", "income_statement", "cash_flow_statement",
                     "financial_indicators", "dividend_history"]

            for table in tables:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    summary[table] = cursor.fetchone()[0]
                except:
                    summary[table] = 0

            return summary
