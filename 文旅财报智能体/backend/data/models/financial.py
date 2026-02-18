"""
财务数据模型

定义文旅上市公司财务报告的数据结构，使用Pydantic进行数据验证。

包含：
- 资产负债表数据
- 利润表数据
- 现金流量表数据
- 财务指标数据

本模块遵循Pydantic V2语法。
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class FinancialData(BaseModel):
    """
    财务数据模型

    表示一家公司在特定报告期的财务数据。
    包含资产负债表、利润表、现金流量表的主要数据。

    Attributes:
        id: 数据库主键ID（自增）
        stock_code: 股票代码（如 "sh600054"）
        report_date: 报告期日期（如 "2024-12-31"）
        report_type: 报告类型（annual=年度, quarterly=季度）

        # 资产负债表
        total_assets: 总资产
        total_liabilities: 总负债
        equity: 股东权益

        # 利润表
        revenue: 营业收入
        net_profit: 净利润
        gross_profit_margin: 毛利率

        # 现金流量表
        operating_cash_flow: 经营活动现金流

        # 财务指标
        roe: 净资产收益率（ROE）
        roa: 总资产收益率（ROA）
        debt_to_asset_ratio: 资产负债率
        current_ratio: 流动比率

    Example:
        >>> data = FinancialData(
        ...     stock_code="sh600054",
        ...     report_date="2024-12-31",
        ...     report_type="annual",
        ...     revenue=1000000000,
        ...     net_profit=100000000
        ... )
    """

    id: Optional[int] = Field(default=None, description="数据库主键ID")
    stock_code: str = Field(..., description="股票代码，如sh600054")
    report_date: str = Field(..., description="报告期日期，如2024-12-31")
    report_type: str = Field(..., description="报告类型：annual=年度, quarterly=季度")

    # 资产负债表数据
    total_assets: Optional[float] = Field(default=None, description="总资产（元）")
    total_liabilities: Optional[float] = Field(default=None, description="总负债（元）")
    equity: Optional[float] = Field(default=None, description="股东权益（元）")

    # 利润表数据
    revenue: Optional[float] = Field(default=None, description="营业收入（元）")
    net_profit: Optional[float] = Field(default=None, description="净利润（元）")
    gross_profit_margin: Optional[float] = Field(default=None, description="毛利率（%）")

    # 现金流量表数据
    operating_cash_flow: Optional[float] = Field(default=None, description="经营活动现金流（元）")

    # 财务指标
    roe: Optional[float] = Field(default=None, description="净资产收益率ROE（%）")
    roa: Optional[float] = Field(default=None, description="总资产收益率ROA（%）")
    debt_to_asset_ratio: Optional[float] = Field(default=None, description="资产负债率（%）")
    current_ratio: Optional[float] = Field(default=None, description="流动比率")

    class Config:
        """Pydantic配置"""
        json_schema_extra = {
            "example": {
                "stock_code": "sh600054",
                "report_date": "2024-12-31",
                "report_type": "annual",
                "total_assets": 5000000000,
                "revenue": 1000000000,
                "net_profit": 100000000,
                "roe": 15.5
            }
        }

    def __str__(self) -> str:
        """字符串表示"""
        return f"{self.stock_code} {self.report_date} 营收:{self.revenue}"


class QuarterlyData(BaseModel):
    """
    季度财务数据模型

    表示一家公司在特定季度的财务数据。

    Attributes:
        id: 数据库主键ID（自增）
        stock_code: 股票代码（如 "sh600054"）
        year: 年份（如 2024）
        quarter: 季度（1/2/3/4）
        revenue: 季度营业收入
        net_profit: 季度净利润
        operating_cash_flow: 季度经营现金流
    """

    id: Optional[int] = Field(default=None, description="数据库主键ID")
    stock_code: str = Field(..., description="股票代码，如sh600054")
    year: int = Field(..., description="年份，如2024")
    quarter: int = Field(..., ge=1, le=4, description="季度：1/2/3/4")
    revenue: Optional[float] = Field(default=None, description="季度营业收入（元）")
    net_profit: Optional[float] = Field(default=None, description="季度净利润（元）")
    operating_cash_flow: Optional[float] = Field(default=None, description="季度经营现金流（元）")

    class Config:
        """Pydantic配置"""
        json_schema_extra = {
            "example": {
                "stock_code": "sh600054",
                "year": 2024,
                "quarter": 3,
                "revenue": 300000000,
                "net_profit": 30000000
            }
        }

    def __str__(self) -> str:
        """字符串表示"""
        return f"{self.stock_code} {self.year}Q{self.quarter}"
