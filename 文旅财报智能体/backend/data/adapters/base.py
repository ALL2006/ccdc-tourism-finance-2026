"""
数据源适配器抽象基类

本模块定义了数据源适配器的抽象接口，所有具体的数据源适配器
（如AKShareAdapter、TushareAdapter）都必须实现这些接口方法。

设计模式：适配器模式、策略模式
目的：解耦数据源实现，便于后期扩展和切换数据源
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class DataAdapter(ABC):
    """
    数据源适配器抽象基类

    定义了所有数据源适配器必须实现的接口方法，确保不同数据源
    提供统一的数据访问方式。

    使用方法：
        adapter = AKShareAdapter()
        companies = adapter.get_stock_list()
        data = adapter.get_financial_data("sh600054", "2020-01-01", "2024-12-31")
    """

    @abstractmethod
    def get_stock_list(self) -> List[Dict[str, Any]]:
        """
        获取文旅公司股票列表

        返回预定义的8家文旅上市公司列表

        Returns:
            List[Dict[str, Any]]: 公司列表，每个元素包含：
                - stock_code: 股票代码（如 "sh600054"）
                - company_name: 公司名称（如 "黄山旅游"）
                - type: 公司类型（如 "景点旅游"）

        Example:
            >>> adapter = AKShareAdapter()
            >>> companies = adapter.get_stock_list()
            >>> assert len(companies) == 8
            >>> assert companies[0]["stock_code"] == "sh600054"
        """
        pass

    @abstractmethod
    def get_financial_data(
        self,
        stock_code: str,
        start_date: str,
        end_date: str
    ) -> List[Dict[str, Any]]:
        """
        获取财务数据

        获取指定公司的财务数据摘要，包括资产负债表、利润表、现金流量表等。

        Args:
            stock_code: 股票代码（如 "sh600054"）
            start_date: 开始日期（格式：YYYY-MM-DD）
            end_date: 结束日期（格式：YYYY-MM-DD）

        Returns:
            List[Dict[str, Any]]: 财务数据列表，每个元素包含：
                - 报告期: 报告期日期
                - 资产总计: 总资产
                - 营业总收入: 营业收入
                - 净利润: 净利润
                - 其他财务指标...

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_financial_data("sh600054", "2020-01-01", "2024-12-31")
            >>> assert len(data) > 0
            >>> assert "报告期" in data[0]
        """
        pass

    @abstractmethod
    def get_quarterly_data(
        self,
        stock_code: str,
        year: int,
        quarter: int
    ) -> List[Dict[str, Any]]:
        """
        获取季度财务数据

        获取指定公司在指定年份和季度的财务数据。

        Args:
            stock_code: 股票代码（如 "sh600054"）
            year: 年份（如 2024）
            quarter: 季度（1/2/3/4）

        Returns:
            List[Dict[str, Any]]: 季度财务数据列表

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_quarterly_data("sh600054", 2024, 3)
            >>> assert len(data) > 0
        """
        pass

    @abstractmethod
    def get_financial_indicator(self, stock_code: str) -> List[Dict[str, Any]]:
        """
        获取财务指标

        获取指定公司的财务分析指标，包括ROE、ROA、负债率等。

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            List[Dict[str, Any]]: 财务指标列表，每个元素包含：
                - ROE: 净资产收益率
                - ROA: 总资产收益率
                - 资产负债率: 负债率
                - 流动比率: 流动比率
                - 其他财务指标...

        Example:
            >>> adapter = AKShareAdapter()
            >>> data = adapter.get_financial_indicator("sh600054")
            >>> assert len(data) > 0
        """
        pass
