"""
API数据模型

定义所有API请求和响应的Pydantic模型，用于数据验证和序列化。
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


# ==================== 请求模型 ====================

class StockCodeRequest(BaseModel):
    """单个股票代码请求"""
    stock_code: str = Field(
        ...,
        description="股票代码（如 sh600054）"
    )
    year: Optional[int] = Field(
        None,
        description="年份（可选，如 2024），用于筛选特定年份的财务数据"
    )

    @field_validator('stock_code')
    @classmethod
    def validate_stock_code(cls, v: str) -> str:
        """验证股票代码格式和有效性"""
        v = v.lower()
        # 验证格式
        if not (v.startswith('sh') or v.startswith('sz')):
            raise ValueError("股票代码必须以sh或sz开头")

        # 验证8家目标公司
        valid_codes = {
            'sh600054',  # 黄山旅游
            'sz000888',  # 峨眉山A
            'sz002059',  # 云南旅游
            'sh600138',  # 中青旅
            'sh601888',  # 中国中免
            'sz300144',  # 宋城演艺
            'sz000069',  # 华侨城A
            'sh600754',  # 锦江酒店
        }
        if v not in valid_codes:
            raise ValueError(
                f"不支持的股票代码。支持的8家公司："
                f"sh600054(黄山旅游)、sz000888(峨眉山A)、sz002059(云南旅游)、"
                f"sh600138(中青旅)、sh601888(中国中免)、sz300144(宋城演艺)、"
                f"sz000069(华侨城A)、sh600754(锦江酒店)"
            )
        return v

    class Config:
        json_schema_extra = {
            "example": {"stock_code": "sh600054"}
        }


class StockCodesRequest(BaseModel):
    """多个股票代码请求（用于对比分析）"""
    stock_codes: List[str] = Field(
        ...,
        description="股票代码列表，至少2个，最多8个"
    )

    @field_validator('stock_codes')
    @classmethod
    def validate_stock_codes(cls, v: List[str]) -> List[str]:
        """验证股票代码列表"""
        if len(v) < 2:
            raise ValueError("至少需要2个股票代码进行对比")
        if len(v) > 8:
            raise ValueError("最多支持8个股票代码进行对比")

        # 转小写并去重
        v = list(set(code.lower() for code in v))

        # 验证每个代码
        valid_codes = {
            'sh600054', 'sz000888', 'sz002059',
            'sh600138', 'sh601888', 'sz300144',
            'sz000069', 'sh600754'
        }
        for code in v:
            if code not in valid_codes:
                raise ValueError(f"无效的股票代码: {code}")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "stock_codes": ["sh600054", "sz000888", "sh600138"]
            }
        }


class ChatRequest(BaseModel):
    """对话请求"""
    message: str = Field(
        ...,
        description="用户消息",
        min_length=1,
        max_length=2000
    )
    session_id: Optional[str] = Field(
        None,
        description="会话ID（用于多轮对话）"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "message": "黄山旅游的财务状况怎么样？",
                "session_id": "optional-session-id"
            }
        }


class AIInsightsRequest(BaseModel):
    """AI洞察请求"""
    stock_code: str = Field(..., description="股票代码")
    modules: List[str] = Field(
        default=["health_overview", "financial_analysis", "risk_assessment", "ai_insights"],
        description="要包含的报告模块"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "stock_code": "sh600054",
                "modules": ["health_overview", "financial_analysis", "risk_assessment", "ai_insights"]
            }
        }


class FullReportRequest(BaseModel):
    """完整报告导出请求"""
    stock_code: str = Field(..., description="股票代码")
    modules: List[str] = Field(
        default=["company_info", "health_overview", "financial_analysis", "risk_assessment"],
        description="要包含的报告模块"
    )
    include_ai: bool = Field(default=False, description="是否包含AI分析")

    class Config:
        json_schema_extra = {
            "example": {
                "stock_code": "sh600054",
                "modules": ["company_info", "health_overview", "financial_analysis", "risk_assessment"],
                "include_ai": True
            }
        }


# ==================== 响应模型 ====================

class BaseResponse(BaseModel):
    """基础响应模型"""
    success: bool
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    error: str = Field(..., description="错误信息")
    error_code: Optional[str] = Field(None, description="错误代码")
    detail: Optional[str] = Field(None, description="详细错误信息")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class SuccessResponse(BaseModel):
    """成功响应"""
    success: bool = True
    message: Optional[str] = Field(None, description="可选的成功消息")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class FinancialAnalysisResponse(SuccessResponse):
    """财务分析响应"""
    data: Dict[str, Any] = Field(..., description="财务分析结果")
    company_info: Optional[Dict[str, Any]] = Field(None, description="公司信息")


class RiskAnalysisResponse(SuccessResponse):
    """风险评估响应"""
    data: Dict[str, Any] = Field(..., description="风险评估结果")
    risk_count: int = Field(..., description="检测到的风险数量")
    risk_level: str = Field(..., description="整体风险等级")


class TourismAnalysisResponse(SuccessResponse):
    """文旅特色分析响应"""
    data: Dict[str, Any] = Field(..., description="文旅特色分析结果")


class FullAnalysisResponse(SuccessResponse):
    """全面分析响应"""
    company: Dict[str, Any] = Field(..., description="公司信息")
    financial: Dict[str, Any] = Field(..., description="财务分析")
    risk: Dict[str, Any] = Field(..., description="风险分析")
    tourism: Dict[str, Any] = Field(..., description="文旅特色分析")
    summary: Dict[str, Any] = Field(..., description="综合摘要")


class ComparisonResponse(SuccessResponse):
    """多公司对比响应"""
    results: Dict[str, Dict] = Field(..., description="各公司分析结果")
    comparison: Dict[str, Any] = Field(..., description="对比数据")
    ranking: Dict[str, Any] = Field(..., description="排名结果")


class ChatResponse(SuccessResponse):
    """对话响应"""
    reply: str = Field(..., description="智能体回复")
    session_id: Optional[str] = Field(None, description="会话ID")


class ReportResponse(SuccessResponse):
    """报告生成响应"""
    report: str = Field(..., description="生成的报告文本")
    format: str = Field(default="text", description="报告格式")
    stock_code: str = Field(..., description="股票代码")
    company_name: str = Field(..., description="公司名称")
