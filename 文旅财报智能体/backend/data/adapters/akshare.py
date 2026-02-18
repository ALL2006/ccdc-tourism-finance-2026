"""
AKShare数据适配器

本模块实现了基于AKShare的数据源适配器，用于获取A股文旅上市公司的财务数据。

AKShare是一个免费、开源的财经数据接口库，无需注册即可使用。
本项目使用AKShare获取8家文旅上市公司的财务数据。

已验证可用接口：
- stock_financial_abstract: 财务数据摘要（推荐使用）
- stock_individual_info_em: 股票基本信息

注意事项：
1. 某些接口（如stock_balance_sheet_by_yearly_em）可能因网站结构变化而不可用
2. 使用已验证的接口进行开发
3. 如遇到接口不可用，可参考AKShare官方文档寻找替代接口
"""

import akshare as ak
import pandas as pd
from typing import List, Dict, Any, Optional
from .base import DataAdapter

# 导入指标映射配置（优先使用修复版）
try:
    from backend.data.config.indicator_mapping_fixed import INDICATOR_MAPPING
except ImportError:
    try:
        from data.config.indicator_mapping_fixed import INDICATOR_MAPPING
    except ImportError:
        # 如果修复版不存在，尝试旧版
        try:
            from backend.data.config.indicator_mapping import INDICATOR_MAPPING
        except ImportError:
            try:
                from data.config.indicator_mapping import INDICATOR_MAPPING
            except ImportError:
                # 如果导入失败，将在运行时处理
                INDICATOR_MAPPING = None


class AKShareAdapter(DataAdapter):
    """
    AKShare数据适配器

    使用AKShare库获取A股文旅上市公司的财务数据。

    目标公司（8家）：
        - 景点旅游：黄山旅游、峨眉山A、云南旅游
        - 旅行社：中青旅、中国中免
        - 文化娱乐：宋城演艺、华侨城A
        - 酒店餐饮：锦江酒店

    Attributes:
        name: 适配器名称
        COMPANIES: 目标公司列表

    Example:
        >>> adapter = AKShareAdapter()
        >>> companies = adapter.get_stock_list()
        >>> data = adapter.get_financial_data("sh600054", "2020-01-01", "2024-12-31")
    """

    # 8家目标公司 - 深度分析对象
    COMPANIES = [
        {"stock_code": "sh600054", "company_name": "黄山旅游", "type": "景点旅游"},
        {"stock_code": "sz000888", "company_name": "峨眉山A", "type": "景点旅游"},
        {"stock_code": "sz002059", "company_name": "云南旅游", "type": "景点旅游"},
        {"stock_code": "sh600138", "company_name": "中青旅", "type": "旅行社"},
        {"stock_code": "sh601888", "company_name": "中国中免", "type": "旅行社"},
        {"stock_code": "sz300144", "company_name": "宋城演艺", "type": "文化娱乐"},
        {"stock_code": "sz000069", "company_name": "华侨城A", "type": "文化娱乐"},
        {"stock_code": "sh600754", "company_name": "锦江酒店", "type": "酒店餐饮"},
    ]

    def __init__(self):
        """初始化AKShare适配器"""
        self.name = "AKShare"

    def get_stock_list(self) -> List[Dict[str, Any]]:
        """
        获取文旅公司股票列表

        返回预定义的8家文旅上市公司列表。

        Returns:
            List[Dict[str, Any]]: 公司列表，每个元素包含：
                - stock_code: 股票代码（如 "sh600054"）
                - company_name: 公司名称（如 "黄山旅游"）
                - type: 公司类型（如 "景点旅游"）

        Example:
            >>> adapter = AKShareAdapter()
            >>> companies = adapter.get_stock_list()
            >>> assert len(companies) == 8
            >>> assert companies[0]["company_name"] == "黄山旅游"
        """
        return self.COMPANIES

    def get_financial_data(
        self,
        stock_code: str,
        start_date: str,
        end_date: str
    ) -> List[Dict[str, Any]]:
        """
        获取财务数据摘要（使用已验证接口）

        使用AKShare的stock_financial_abstract接口获取财务数据摘要。
        该接口已验证可用，返回包含主要财务指标的数据。

        Args:
            stock_code: 股票代码（如 "sh600054"）
            start_date: 开始日期（格式：YYYY-MM-DD，暂未实现过滤）
            end_date: 结束日期（格式：YYYY-MM-DD，暂未实现过滤）

        Returns:
            List[Dict[str, Any]]: 财务数据列表，每个元素包含：
                - 报告期: 报告期日期
                - 资产总计: 总资产
                - 营业总收入: 营业收入
                - 净利润: 净利润
                - 其他财务指标...

        Raises:
            Exception: 当AKShare接口调用失败时

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_financial_data("sh600054", "2020-01-01", "2024-12-31")
            >>> assert len(data) > 0
            >>> assert "报告期" in data[0]
        """
        # 去除前缀获取纯数字代码（AKShare接口需要纯数字）
        code = self._extract_code(stock_code)

        try:
            # 使用已验证可用的接口
            df = ak.stock_financial_abstract(symbol=code)
            return df.to_dict('records')
        except Exception as e:
            raise Exception(f"获取财务数据失败: {e}")

    def get_quarterly_data(
        self,
        stock_code: str,
        year: int,
        quarter: int
    ) -> List[Dict[str, Any]]:
        """
        获取季度财务数据

        获取指定公司在指定年份和季度的财务数据。
        注意：此接口可能因网站结构变化而不可用。

        Args:
            stock_code: 股票代码（如 "sh600054"）
            year: 年份（如 2024）
            quarter: 季度（1/2/3/4）

        Returns:
            List[Dict[str, Any]]: 季度财务数据列表

        Raises:
            Exception: 当AKShare接口调用失败时

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_quarterly_data("sh600054", 2024, 3)
        """
        code = self._extract_code(stock_code)

        try:
            # 使用已验证可用的stock_financial_abstract接口
            df = ak.stock_financial_abstract(symbol=code)

            # 季度报告期识别：03、06、09、12
            quarter_suffixes = {1: "0331", 2: "0630", 3: "0930", 4: "1231"}

            # 筛选目标季度的数据列
            target_suffix = quarter_suffixes.get(quarter, "")
            quarter_cols = [col for col in df.columns if col.endswith(target_suffix)]

            if not quarter_cols:
                return []

            # 转换为长格式
            result = df.to_dict('records')

            # 添加季度信息和筛选
            filtered_result = []
            for record in result:
                # 识别季度
                for q, suffix in quarter_suffixes.items():
                    if any(col.endswith(suffix) for col in record if col in df.columns):
                        record['quarter'] = q
                        record['year'] = year
                        filtered_result.append(record)
                        break

            return filtered_result
        except Exception as e:
            print(f"[WARN] 获取季度数据失败 ({stock_code} {year}Q{quarter}): {e}")
            return []

    def get_financial_indicator(self, stock_code: str) -> List[Dict[str, Any]]:
        """
        获取财务指标

        获取指定公司的财务分析指标，包括ROE、ROA、负债率等。
        注意：此接口可能因网站结构变化而不可用。

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            List[Dict[str, Any]]: 财务指标列表

        Raises:
            Exception: 当AKShare接口调用失败时

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_financial_indicator("sh600054")
        """
        code = self._extract_code(stock_code)

        try:
            # 获取财务分析指标
            df = ak.stock_financial_analysis_indicator(symbol=code)
            return df.to_dict('records')
        except Exception as e:
            # 如果接口不可用，返回空列表或使用备用接口
            print(f"警告: 财务指标接口可能不可用 - {e}")
            return []

    def _extract_code(self, stock_code: str) -> str:
        """
        从股票代码中提取纯数字代码

        AKShare接口需要纯数字代码，需要去除sh/sz前缀。

        Args:
            stock_code: 带前缀的股票代码（如 "sh600054"）

        Returns:
            str: 纯数字股票代码（如 "600054"）

        Example:
            >>> adapter = AKShareAdapter()
            >>> assert adapter._extract_code("sh600054") == "600054"
            >>> assert adapter._extract_code("sz000888") == "000888"
        """
        if stock_code.startswith(('sh', 'sz')):
            return stock_code[2:]
        return stock_code

    def get_company_info(self, stock_code: str) -> Dict[str, Any]:
        """
        获取公司基本信息

        获取指定公司的基本信息，如公司全称、上市日期等。

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            Dict[str, Any]: 公司基本信息

        Raises:
            Exception: 当AKShare接口调用失败时

        Example:
            >>> adapter = AKShareAdapter()
            >>> info = adapter.get_company_info("sh600054")
            >>> assert "item" in info
        """
        code = self._extract_code(stock_code)

        try:
            df = ak.stock_individual_info_em(symbol=code)
            # 将DataFrame转换为字典
            return df.set_index('item').to_dict('index')
        except Exception as e:
            raise Exception(f"获取公司信息失败: {e}")

    # ========== 扩展数据获取方法 ==========

    def get_stock_prices(
        self,
        stock_code: str,
        start_date: str = "20200101",
        end_date: str = "20251231",
        adjust: str = "qfq"
    ) -> List[Dict[str, Any]]:
        """
        获取股票历史行情数据

        使用AKShare的stock_zh_a_hist接口获取历史K线数据。

        Args:
            stock_code: 股票代码（如 "sh600054"）
            start_date: 开始日期（格式：YYYYMMDD）
            end_date: 结束日期（格式：YYYYMMDD）
            adjust: 复权类型 ("": 不复权, "qfq": 前复权, "hfq": 后复权)

        Returns:
            List[Dict[str, Any]]: 行情数据列表，包含：
                - 日期: 交易日期
                - 开盘价、最高价、最低价、收盘价
                - 成交量、成交额
                - 振幅、涨跌幅、涨跌额
                - 换手率

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_stock_prices("sh600054", "20240101", "20241231")
        """
        code = self._extract_code(stock_code)

        try:
            df = ak.stock_zh_a_hist(
                symbol=code,
                period="daily",
                start_date=start_date,
                end_date=end_date,
                adjust=adjust
            )
            return df.to_dict('records')
        except Exception as e:
            print(f"[WARN] 获取行情数据失败: {e}")
            return []

    def get_balance_sheet(
        self,
        stock_code: str
    ) -> List[Dict[str, Any]]:
        """
        获取资产负债表数据

        使用AKShare的stock_balance_sheet_by_report_em接口获取资产负债表。

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            List[Dict[str, Any]]: 资产负债表数据

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_balance_sheet("sh600054")
        """
        code = self._extract_code(stock_code)

        try:
            df = ak.stock_balance_sheet_by_report_em(symbol=code)
            return df.to_dict('records')
        except Exception as e:
            print(f"[WARN] 获取资产负债表失败: {e}")
            return []

    def get_income_statement(
        self,
        stock_code: str
    ) -> List[Dict[str, Any]]:
        """
        获取利润表数据

        使用AKShare的stock_profit_sheet_by_report_em接口获取利润表。

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            List[Dict[str, Any]]: 利润表数据

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_income_statement("sh600054")
        """
        code = self._extract_code(stock_code)

        try:
            df = ak.stock_profit_sheet_by_report_em(symbol=code)
            return df.to_dict('records')
        except Exception as e:
            print(f"[WARN] 获取利润表失败: {e}")
            return []

    def get_cash_flow_statement(
        self,
        stock_code: str
    ) -> List[Dict[str, Any]]:
        """
        获取现金流量表数据

        使用AKShare的stock_cash_flow_sheet_by_report_em接口获取现金流量表。

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            List[Dict[str, Any]]: 现金流量表数据

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_cash_flow_statement("sh600054")
        """
        code = self._extract_code(stock_code)

        try:
            df = ak.stock_cash_flow_sheet_by_report_em(symbol=code)
            return df.to_dict('records')
        except Exception as e:
            print(f"[WARN] 获取现金流量表失败: {e}")
            return []

    def get_financial_indicators_detail(
        self,
        stock_code: str
    ) -> List[Dict[str, Any]]:
        """
        获取详细财务指标

        使用AKShare的stock_financial_analysis_indicator接口获取财务分析指标。

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            List[Dict[str, Any]]: 财务指标数据

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_financial_indicators_detail("sh600054")
        """
        code = self._extract_code(stock_code)

        try:
            df = ak.stock_financial_analysis_indicator(symbol=code)
            return df.to_dict('records')
        except Exception as e:
            print(f"[WARN] 获取财务指标失败: {e}")
            return []

    def get_dividends(
        self,
        stock_code: str
    ) -> List[Dict[str, Any]]:
        """
        获取分红送股数据

        使用AKShare的stock_dividend_cninfo接口获取分红历史。
        该接口已验证可用，返回25条记录。

        字段映射（使用列索引访问，避免中文列名编码问题）：
        - 列索引1 (实施公告日) -> dividend_year
        - 列索引4 (每股现金) -> cash_dividend

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            List[Dict[str, Any]]: 分红送股数据

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_dividends("sh600054")
        """
        code = self._extract_code(stock_code)

        try:
            # 使用已验证可用的 stock_dividend_cninfo 接口
            df = ak.stock_dividend_cninfo(symbol=code)
            if df is not None and not df.empty:
                records = []

                # 使用列索引访问数据，避免中文列名编码问题
                for idx in range(len(df)):
                    row = df.iloc[idx]
                    record = {
                        "stock_code": stock_code,
                        "dividend_year": None,
                        "cash_dividend": None,
                        "announcement_date": None
                    }

                    # 列索引1是实施公告日，列索引4是每股现金
                    try:
                        if len(df.columns) > 4:
                            # 获取实施公告日（列索引1）
                            if idx < len(df):
                                val = df.iloc[idx, 1]  # 使用iloc获取值
                                if val and pd.notna(val):
                                    record["dividend_year"] = str(val)[:4]
                                    record["announcement_date"] = str(val)

                            # 获取每股现金（列索引4）
                            if idx < len(df):
                                val = df.iloc[idx, 4]
                                if val and pd.notna(val):
                                    record["cash_dividend"] = float(val)

                        # 只保留有效记录
                        if record.get("dividend_year") and record.get("dividend_year") != "None":
                            records.append(record)
                    except Exception as e:
                        continue

                return records
            else:
                print(f"[WARN] stock_dividend_cninfo返回空数据: {stock_code}")
                return []
        except Exception as e:
            print(f"[WARN] 获取分红数据失败: {e}")
            return []

    # ========== 新增：基于stock_financial_abstract的数据获取方法 ==========

    def get_financial_abstract_wide(self, stock_code: str) -> pd.DataFrame:
        """
        获取财务数据摘要（宽格式）

        使用已验证可用的stock_financial_abstract接口获取数据。
        返回DataFrame包含80+财务指标，每个指标有多个报告期的数据。

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            pd.DataFrame: 宽格式财务数据，行=指标，列=报告期
                        第一列为"指标"，其余列为报告期（YYYYMMDD格式）

        Raises:
            Exception: 当API调用失败时

        Example:
            >>> adapter = AKShareAdapter()
            >>> df = adapter.get_financial_abstract_wide("sh600054")
            >>> print(f"获取到 {df.shape[0]} 个指标，{df.shape[1]-2} 个报告期")
        """
        code = self._extract_code(stock_code)

        try:
            df = ak.stock_financial_abstract(symbol=code)
            return df
        except Exception as e:
            raise Exception(f"获取财务摘要数据失败 ({stock_code}): {e}")

    def transform_financial_abstract_to_normalized(
        self,
        wide_df: pd.DataFrame,
        stock_code: str
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        将宽格式的财务摘要数据转换为符合数据库schema的标准化格式

        stock_financial_abstract返回的数据格式为：
        - 行：各个财务指标（如"营业收入"、"净利润"等）
        - 列：报告期（如"20241231"、"20231231"等）

        本方法将其转换为数据库所需的格式，每个报告期一条记录。

        Args:
            wide_df: 宽格式DataFrame（来自stock_financial_abstract）
                    必须包含"指标"列，其余列为报告期（YYYYMMDD格式）
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            Dict[str, List[Dict]]: 包含4个表的标准化数据
                - balance_sheet: 资产负债表数据列表
                - income_statement: 利润表数据列表
                - cash_flow_statement: 现金流量表数据列表
                - financial_indicators: 财务指标数据列表

        Example:
            >>> adapter = AKShareAdapter()
            >>> wide_df = adapter.get_financial_abstract_wide("sh600054")
            >>> normalized = adapter.transform_financial_abstract_to_normalized(wide_df, "sh600054")
            >>> print(f"资产负债表: {len(normalized['balance_sheet'])} 条记录")
        """
        # 使用模块级别的INDICATOR_MAPPING，如果未导入则尝试动态导入
        indicator_mapping = INDICATOR_MAPPING
        if indicator_mapping is None:
            try:
                from backend.data.config.indicator_mapping import INDICATOR_MAPPING as IM
                indicator_mapping = IM
            except ImportError:
                from data.config.indicator_mapping import INDICATOR_MAPPING as IM
                indicator_mapping = IM

        result = {
            "balance_sheet": [],
            "income_statement": [],
            "cash_flow_statement": [],
            "financial_indicators": [],
        }

        # 获取所有日期列（排除"选择"和"指标"列）
        # 日期列格式为YYYYMMDD，长度为8且全为数字
        date_columns = [col for col in wide_df.columns if col.isdigit() and len(col) == 8]

        # 按日期降序排序（最新的数据在前）
        date_columns.sort(reverse=True)

        # 对每个报告期创建记录
        for date_col in date_columns:
            report_date = f"{date_col[:4]}-{date_col[4:6]}-{date_col[6:8]}"

            # 初始化各表的数据字典
            balance_data = {"stock_code": stock_code, "report_date": report_date, "report_type": "annual"}
            income_data = {"stock_code": stock_code, "report_date": report_date, "report_type": "annual"}
            cashflow_data = {"stock_code": stock_code, "report_date": report_date, "report_type": "annual"}
            indicators_data = {"stock_code": stock_code, "report_date": report_date, "report_type": "annual"}

            # 遍历每一行（每个指标）
            for _, row in wide_df.iterrows():
                indicator_name = row["指标"]
                value = row[date_col]

                # 跳过空值或无效值
                if pd.isna(value) or value == "-" or value == "":
                    continue

                # 尝试转换为浮点数
                try:
                    if isinstance(value, str):
                        # 处理中文格式的数字（如"1,234.56"）
                        value = value.replace(",", "").strip()
                    float_value = float(value)
                except (ValueError, TypeError):
                    continue

                # 根据指标映射分配到对应表
                for table_name in ["balance_sheet", "income_statement", "cash_flow_statement", "financial_indicators"]:
                    table_mapping = indicator_mapping.get(table_name, {})
                    if indicator_name in table_mapping:
                        column_name = table_mapping[indicator_name]

                        if table_name == "balance_sheet":
                            balance_data[column_name] = float_value
                        elif table_name == "income_statement":
                            income_data[column_name] = float_value
                        elif table_name == "cash_flow_statement":
                            cashflow_data[column_name] = float_value
                        elif table_name == "financial_indicators":
                            indicators_data[column_name] = float_value

            # 只有当有数据时才添加（至少要有stock_code, report_date, report_type和一个财务字段）
            if len(balance_data) > 3:
                result["balance_sheet"].append(balance_data)
            if len(income_data) > 3:
                result["income_statement"].append(income_data)
            if len(cashflow_data) > 3:
                result["cash_flow_statement"].append(cashflow_data)
            if len(indicators_data) > 3:
                result["financial_indicators"].append(indicators_data)

        return result
