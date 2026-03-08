"""
运营评估API端点

提供财务分析、风险评估、文旅特色分析等API接口。
"""

from fastapi import APIRouter, Depends
import sys
from pathlib import Path
from typing import Annotated

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.analysis.service import AnalysisService
from api.models import (
    StockCodeRequest,
    StockCodesRequest,
    FinancialAnalysisResponse,
    RiskAnalysisResponse,
    TourismAnalysisResponse,
    FullAnalysisResponse,
    ComparisonResponse
)
from api.exceptions import NotFoundException


# 创建全局服务实例
_service: AnalysisService | None = None


def get_service() -> AnalysisService:
    """获取AnalysisService实例"""
    global _service
    if _service is None:
        _service = AnalysisService()
    return _service


router = APIRouter(prefix="/analysis", tags=["运营评估"])


@router.post(
    "/financial",
    response_model=FinancialAnalysisResponse,
    summary="财务分析",
    description="分析公司财务健康状况，包括盈利能力、成长性、偿债能力等指标"
)
async def get_financial_analysis(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)]
) -> FinancialAnalysisResponse:
    """
    获取财务分析结果

    分析内容包括：
    - 盈利能力：ROE、ROA、毛利率、净利率
    - 成长性：营收增长率、净利润增长率
    - 偿债能力：资产负债率、流动比率
    - 健康度评分：0-100分
    """
    result = service.get_financial_analysis(request.stock_code)

    if "error" in result:
        raise NotFoundException(result["error"])

    # 获取公司信息
    company_info = service.repo.get_company_info(request.stock_code)

    return FinancialAnalysisResponse(
        data=result,
        company_info=company_info
    )


@router.post(
    "/risk",
    response_model=RiskAnalysisResponse,
    summary="风险评估",
    description="评估公司潜在风险，包括财务风险、经营风险、文旅特色风险"
)
async def get_risk_analysis(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)]
) -> RiskAnalysisResponse:
    """
    获取风险评估结果

    风险类型包括：
    - 财务风险：现金流、债务、盈利、流动性
    - 经营风险：营收波动
    - 文旅特色风险：疫情恢复度、淡旺季波动
    """
    result = service.get_risk_analysis(request.stock_code)

    if "error" in result:
        raise NotFoundException(result["error"])

    return RiskAnalysisResponse(
        data=result,
        risk_count=result.get("risk_count", 0),
        risk_level=result.get("risk_level", "unknown")
    )


@router.post(
    "/tourism",
    response_model=TourismAnalysisResponse,
    summary="文旅特色分析",
    description="文旅行业特色分析，包括疫情恢复度、营收波动等"
)
async def get_tourism_analysis(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)]
) -> TourismAnalysisResponse:
    """
    获取文旅特色分析结果

    分析内容包括：
    - 疫情恢复度：2024 vs 2019营收对比
    - 营收波动分析
    - 增长趋势分析
    """
    result = service.get_tourism_analysis(request.stock_code)

    if "error" in result:
        raise NotFoundException(result["error"])

    return TourismAnalysisResponse(data=result)


@router.post(
    "/full",
    response_model=FullAnalysisResponse,
    summary="全面分析",
    description="综合分析，包含财务、风险、文旅特色全方位评估"
)
async def get_full_analysis(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)]
) -> FullAnalysisResponse:
    """
    获取全面分析结果

    综合内容包括：
    - 公司基本信息
    - 财务分析（含健康度评分）
    - 风险评估（含风险等级）
    - 文旅特色分析
    - 综合摘要
    """
    result = service.analyze_company(request.stock_code, year=request.year)

    if "error" in result:
        raise NotFoundException(result["error"])

    return FullAnalysisResponse(**result)


@router.post(
    "/compare",
    response_model=ComparisonResponse,
    summary="多公司对比",
    description="对比多家公司的财务和经营指标"
)
async def compare_companies(
    request: StockCodesRequest,
    service: Annotated[AnalysisService, Depends(get_service)]
) -> ComparisonResponse:
    """
    对比多家公司

    返回内容包括：
    - 各公司独立分析结果
    - 对比数据（健康度、风险等级、恢复率）
    - 排名结果
    """
    result = service.analyze_companies(request.stock_codes)

    return ComparisonResponse(**result)


@router.post(
    "/history",
    summary="历史趋势分析",
    description="获取公司多年历史财务数据趋势（1993-2025，32年数据）"
)
async def get_history_trend(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)]
):
    """
    获取历史趋势数据

    返回内容包括：
    - 时间期次（periods）
    - 营收趋势（revenue）
    - 净利润趋势（net_profit）
    - ROE趋势（roe）
    - ROA趋势（roa）
    - 健康度评分历史（health_scores）
    """
    result = service.get_history_trend(request.stock_code)

    if "error" in result:
        raise NotFoundException(result["error"])

    return result
