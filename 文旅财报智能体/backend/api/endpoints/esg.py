"""
ESG分析API端点

提供ESG（环境、社会、治理）分析相关的API接口：
- 单公司ESG分析
- 多公司ESG对比
- ESG趋势分析
- 行业基准查询
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import Optional, List
from pydantic import BaseModel, Field
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.analysis.esg import ESGAnalyzer, ESGResult
from api.models import StockCodeRequest, StockCodesRequest
from api.exceptions import NotFoundException


# 请求/响应模型
class ESGAnalysisRequest(BaseModel):
    """ESG分析请求"""
    stock_code: str = Field(..., description="股票代码")
    year: Optional[int] = Field(None, description="分析年份（可选）")
    use_real_data: bool = Field(True, description="是否使用真实数据采集器（默认启用）")


class ESGCompareRequest(BaseModel):
    """ESG对比请求"""
    stock_codes: List[str] = Field(..., description="股票代码列表")
    year: Optional[int] = Field(None, description="分析年份（可选）")


class ESGTrendRequest(BaseModel):
    """ESG趋势请求"""
    stock_code: str = Field(..., description="股票代码")
    years: int = Field(5, description="趋势年数")


class ESGAnalysisResponse(BaseModel):
    """ESG分析响应"""
    stock_code: str
    company_name: str
    analysis_date: str
    esg_score: float
    esg_rating: str
    esg_level: str
    environmental_score: float
    social_score: float
    governance_score: float
    industry_percentile: float
    environmental_metrics: dict
    social_metrics: dict
    governance_metrics: dict
    risks: List[dict]
    data_sources: List[str] = []


class ESGComparisonResponse(BaseModel):
    """ESG对比响应"""
    comparison: List[dict]
    summary: dict


class ESGTrendResponse(BaseModel):
    """ESG趋势响应"""
    stock_code: str
    company_name: str
    trend: List[dict]
    summary: dict


class BenchmarkResponse(BaseModel):
    """行业基准响应"""
    industry: str
    benchmarks: List[dict]


# 创建全局分析器实例
_analyzer: ESGAnalyzer | None = None


def get_analyzer(use_real_collector: bool = False) -> ESGAnalyzer:
    """
    获取ESG分析器实例

    Args:
        use_real_collector: 是否使用真实数据采集器
    """
    global _analyzer
    if _analyzer is None or use_real_collector:
        # 使用配置模块中的正确数据库路径
        from data.config import get_db_path
        _analyzer = ESGAnalyzer(db_path=get_db_path(), use_real_collector=use_real_collector)
    return _analyzer


# 创建路由器
router = APIRouter(prefix="/esg", tags=["ESG分析"])


@router.post(
    "/analyze",
    response_model=ESGAnalysisResponse,
    summary="ESG分析",
    description="分析公司ESG（环境、社会、治理）表现，提供ESG评级和多维度评分"
)
async def analyze_esg(
    request: ESGAnalysisRequest
) -> ESGAnalysisResponse:
    """
    获取ESG分析结果

    分析内容包括：
    - ESG总分和等级（AAA/AA/A/BBB/BB）
    - 环境维度评分（碳排放、环保投资、绿色专利等）
    - 社会维度评分（社保缴纳、员工培训、性别多样性等）
    - 治理维度评分（独立董事、关联交易、审计意见等）
    - 行业对比数据
    - ESG风险识别
    """
    analyzer = get_analyzer(use_real_collector=request.use_real_data)
    """
    获取ESG分析结果

    分析内容包括：
    - ESG总分和等级（AAA/AA/A/BBB/BB）
    - 环境维度评分（碳排放、环保投资、绿色专利等）
    - 社会维度评分（社保缴纳、员工培训、性别多样性等）
    - 治理维度评分（独立董事、关联交易、审计意见等）
    - 行业对比数据
    - ESG风险识别
    """
    result = analyzer.analyze(request.stock_code, year=request.year)

    if not result.success:
        raise NotFoundException(result.error)

    return ESGAnalysisResponse(
        stock_code=result.stock_code,
        company_name=result.company_name,
        analysis_date=result.analysis_date,
        esg_score=result.esg_score,
        esg_rating=result.esg_rating,
        esg_level=result.esg_level,
        environmental_score=result.environmental_score,
        social_score=result.social_score,
        governance_score=result.governance_score,
        industry_percentile=result.industry_percentile,
        environmental_metrics=result.environmental_metrics,
        social_metrics=result.social_metrics,
        governance_metrics=result.governance_metrics,
        risks=result.risks,
        data_sources=analyzer.REAL_DATA_SOURCES if request.use_real_data else analyzer.DATA_SOURCES
    )


@router.post(
    "/compare",
    response_model=ESGComparisonResponse,
    summary="ESG对比",
    description="对比多家公司的ESG表现"
)
async def compare_esg(
    request: ESGCompareRequest,
    analyzer: ESGAnalyzer = Depends(get_analyzer)
) -> ESGComparisonResponse:
    """
    获取ESG对比结果

    对比内容包括：
    - ESG总分对比
    - 三维度评分对比
    - ESG等级对比
    - 行业排名对比
    """
    comparison = []

    for stock_code in request.stock_codes:
        result = analyzer.analyze(stock_code, year=request.year)
        if result.success:
            comparison.append({
                "stock_code": result.stock_code,
                "company_name": result.company_name,
                "esg_score": result.esg_score,
                "esg_rating": result.esg_rating,
                "environmental_score": result.environmental_score,
                "social_score": result.social_score,
                "governance_score": result.governance_score,
                "industry_percentile": result.industry_percentile
            })

    # 计算对比统计
    if comparison:
        scores = [c["esg_score"] for c in comparison]
        summary = {
            "highest": max(comparison, key=lambda x: x["esg_score"]),
            "lowest": min(comparison, key=lambda x: x["esg_score"]),
            "average": sum(scores) / len(scores),
            "count": len(comparison)
        }
    else:
        summary = {}

    return ESGComparisonResponse(
        comparison=comparison,
        summary=summary
    )


@router.post(
    "/trend",
    response_model=ESGTrendResponse,
    summary="ESG趋势",
    description="分析公司ESG表现的时间趋势"
)
async def get_esg_trend(
    request: ESGTrendRequest,
    analyzer: ESGAnalyzer = Depends(get_analyzer)
) -> ESGTrendResponse:
    """
    获取ESG趋势分析

    趋势内容包括：
    - 历年ESG总分变化
    - 三维度评分趋势
    - ESG等级变化
    - 改进/退化分析
    """
    # 获取多年数据
    trend = []
    import datetime
    current_year = datetime.datetime.now().year

    for i in range(request.years):
        year = current_year - i
        result = analyzer.analyze(request.stock_code, year=year)
        if result.success:
            trend.append({
                "year": year,
                "esg_score": result.esg_score,
                "esg_rating": result.esg_rating,
                "environmental_score": result.environmental_score,
                "social_score": result.social_score,
                "governance_score": result.governance_score
            })

    # 计算趋势统计
    summary = {}
    if len(trend) >= 2:
        first_score = trend[-1]["esg_score"]
        last_score = trend[0]["esg_score"]
        change = last_score - first_score
        summary = {
            "start_year": trend[-1]["year"],
            "end_year": trend[0]["year"],
            "start_score": first_score,
            "end_score": last_score,
            "change": round(change, 1),
            "trend": "improving" if change > 0 else "declining" if change < 0 else "stable"
        }

    return ESGTrendResponse(
        stock_code=request.stock_code,
        company_name=trend[0]["company_name"] if trend else "",
        trend=trend,
        summary=summary
    )


@router.get(
    "/benchmark",
    response_model=BenchmarkResponse,
    summary="行业基准",
    description="获取ESG行业基准数据"
)
async def get_benchmark(
    analyzer: ESGAnalyzer = Depends(get_analyzer)
) -> BenchmarkResponse:
    """
    获取ESG行业基准

    返回内容包括：
    - 文旅行业ESG平均值
    - 历年基准变化
    - 样本公司数
    - 数据来源
    """
    import sqlite3

    try:
        conn = sqlite3.connect(analyzer.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT industry, year, e_avg, s_avg, g_avg, sample_size, data_source
            FROM esg_benchmarks
            WHERE industry = '文旅'
            ORDER BY year DESC
        """)
        rows = cursor.fetchall()
        conn.close()

        benchmarks = [
            {
                "year": row[1],
                "e_avg": row[2],
                "s_avg": row[3],
                "g_avg": row[4],
                "esg_avg": round(row[2]*0.35 + row[3]*0.35 + row[4]*0.3, 1),
                "sample_size": row[5],
                "data_source": row[6]
            }
            for row in rows
        ]

        return BenchmarkResponse(
            industry="文旅",
            benchmarks=benchmarks
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询基准数据失败: {str(e)}")
