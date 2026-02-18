"""
分析引擎抽象基类

定义所有分析引擎的统一接口，确保各分析模块遵循相同的设计模式。

设计模式：
- 策略模式：不同分析引擎实现相同接口
- 模板方法模式：定义分析流程框架
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from pydantic import BaseModel


class AnalysisResult(BaseModel):
    """
    分析结果基类

    所有分析引擎返回统一格式的结果。

    Attributes:
        stock_code: 股票代码
        company_name: 公司名称
        analysis_date: 分析日期
        details: 分析详情（字典，各引擎自定义结构）
        success: 分析是否成功
        error: 错误信息（如果失败）
    """

    stock_code: str
    company_name: str = ""
    analysis_date: str = ""
    details: Dict[str, Any] = {}
    success: bool = True
    error: str = ""

    class Config:
        """Pydantic配置"""
        json_schema_extra = {
            "example": {
                "stock_code": "sh600054",
                "company_name": "黄山旅游",
                "analysis_date": "2024-12-31",
                "details": {"health_score": 75.5},
                "success": True
            }
        }


class AnalysisEngine(ABC):
    """
    分析引擎抽象基类

    所有具体分析引擎（财务分析、风险评估、文旅特色分析）都必须继承此类。

    使用方法：
        analyzer = FinancialAnalyzer()
        result = analyzer.analyze("sh600054", financial_data)

    子类需要实现：
        - analyze(): 执行分析并返回AnalysisResult
    """

    @abstractmethod
    def analyze(self, stock_code: str, data: List[Dict[str, Any]]) -> AnalysisResult:
        """
        执行分析

        Args:
            stock_code: 股票代码
            data: 财务数据列表（按日期降序排列）

        Returns:
            AnalysisResult: 分析结果

        Raises:
            ValueError: 当数据格式不正确时
        """

    def _validate_data(self, data: List[Dict[str, Any]]) -> bool:
        """
        验证数据格式

        Args:
            data: 待验证的数据

        Returns:
            bool: 数据是否有效
        """
        if not data or not isinstance(data, list):
            return False
        return True

    def _empty_result(self, stock_code: str, error: str = "无数据") -> AnalysisResult:
        """
        创建空结果（用于数据不足的情况）

        Args:
            stock_code: 股票代码
            error: 错误信息

        Returns:
            AnalysisResult: 空的分析结果
        """
        return AnalysisResult(
            stock_code=stock_code,
            success=False,
            error=error,
            details={}
        )


class Metrics(BaseModel):
    """
    指标基类

    用于存储各类分析指标。

    Attributes:
        name: 指标名称
        value: 指标值
        unit: 单位
        benchmark: 行业基准值
        score: 评分（0-100）
    """

    name: str
    value: float
    unit: str = ""
    benchmark: float = 0
    score: float = 0

    def __str__(self) -> str:
        """字符串表示"""
        if self.unit:
            return f"{self.name}: {self.value}{self.unit}"
        return f"{self.name}: {self.value}"


class RiskItem(BaseModel):
    """
    风险项基类

    用于描述识别到的风险。

    Attributes:
        type: 风险类型
        level: 风险等级（high/medium/low）
        description: 风险描述
        suggestion: 应对建议
        impact: 影响程度（0-100）
    """

    type: str
    level: str  # "high", "medium", "low"
    description: str
    suggestion: str = ""
    impact: float = 50

    class Config:
        """Pydantic配置"""
        json_schema_extra = {
            "example": {
                "type": "现金流风险",
                "level": "high",
                "description": "经营活动现金流为负：-5000万元",
                "suggestion": "关注经营效率，加强应收账款管理",
                "impact": 80
            }
        }
