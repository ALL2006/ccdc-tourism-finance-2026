"""
公司信息数据模型

定义文旅上市公司的数据结构，使用Pydantic进行数据验证。

本模块遵循Pydantic V2语法。
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class Company(BaseModel):
    """
    公司信息模型

    表示一家文旅上市公司的基本信息。

    Attributes:
        id: 数据库主键ID（自增）
        stock_code: 股票代码（如 "sh600054"）
        company_name: 公司名称（如 "黄山旅游"）
        company_type: 公司类型（景点旅游/旅行社/文化娱乐/酒店餐饮）
        listing_date: 上市日期（可选）
        created_at: 记录创建时间

    Example:
        >>> company = Company(
        ...     stock_code="sh600054",
        ...     company_name="黄山旅游",
        ...     company_type="景点旅游"
        ... )
        >>> assert company.stock_code == "sh600054"
    """

    id: Optional[int] = Field(default=None, description="数据库主键ID")
    stock_code: str = Field(..., description="股票代码，如sh600054")
    company_name: str = Field(..., description="公司名称")
    company_type: str = Field(..., description="公司类型：景点旅游/旅行社/文化娱乐/酒店餐饮")
    listing_date: Optional[str] = Field(default=None, description="上市日期")
    created_at: Optional[datetime] = Field(default_factory=datetime.now, description="记录创建时间")

    class Config:
        """Pydantic配置"""
        json_schema_extra = {
            "example": {
                "stock_code": "sh600054",
                "company_name": "黄山旅游",
                "company_type": "景点旅游",
                "listing_date": "1997-05-06"
            }
        }

    def __str__(self) -> str:
        """字符串表示"""
        return f"{self.company_name}({self.stock_code}) - {self.company_type}"
