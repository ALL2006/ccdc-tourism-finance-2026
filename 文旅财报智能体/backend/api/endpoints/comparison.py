"""
公司对比API端点

提供AI智能对比功能，支持多公司、多维度的对比分析。
"""

from fastapi import APIRouter, Depends, BackgroundTasks
from pydantic import BaseModel, Field
import sys
from pathlib import Path
from typing import Annotated, List, Optional
import asyncio
import logging
from datetime import datetime

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.analysis.service import AnalysisService
from core.agent.llm_agent import LLMTourismAgent
from core.agent.comparison_prompts import (
    COMPARISON_SYSTEM_PROMPT,
    FINANCIAL_COMPARISON_PROMPT,
    COMPREHENSIVE_COMPARISON_PROMPT,
    TOURISM_COMPARISON_PROMPT,
    COMPARISON_TEMPLATES,
    DIMENSION_NAMES,
    format_comparison_data
)
from api.models import (
    BaseResponse,
    ErrorResponse,
    StockCodesRequest,
    SuccessResponse
)
from api.exceptions import NotFoundException
from data.repository.finance_repo import FinanceRepository

# 配置日志
logger = logging.getLogger(__name__)


# 创建全局服务实例
_service: AnalysisService | None = None
_llm_agent: LLMTourismAgent | None = None
_repo: FinanceRepository | None = None


def get_service() -> AnalysisService:
    """获取AnalysisService实例"""
    global _service
    if _service is None:
        _service = AnalysisService()
    return _service


def get_llm_agent() -> LLMTourismAgent:
    """获取LLMAgent实例"""
    global _llm_agent
    if _llm_agent is None:
        _llm_agent = LLMTourismAgent()
    return _llm_agent


def get_repo() -> FinanceRepository:
    """获取FinanceRepository实例"""
    global _repo
    if _repo is None:
        _repo = FinanceRepository()
    return _repo


router = APIRouter(prefix="/comparison", tags=["公司对比"])


# ==================== 请求/响应模型 ====================

class SmartComparisonRequest(BaseModel):
    """AI智能对比请求"""
    stock_codes: List[str]
    template: str = "financial"  # 预设模板：financial, comprehensive, tourism
    dimensions: Optional[List[str]] = None  # 自定义维度（template=custom时使用）
    include_ai_analysis: bool = True  # 是否包含AI分析

    class Config:
        json_schema_extra = {
            "example": {
                "stock_codes": ["sh600054", "sz000888", "sh601888"],
                "template": "financial",
                "include_ai_analysis": True
            }
        }


class CompanyComparisonData(BaseModel):
    """公司对比数据"""
    stock_code: str
    company_name: str
    company_type: str
    health_score: Optional[float] = None
    health_level: Optional[str] = None
    revenue: Optional[float] = None
    revenue_growth: Optional[float] = None
    net_profit: Optional[float] = None
    roe: Optional[float] = None
    risk_level: Optional[str] = None
    esg_score: Optional[float] = None
    recovery_rate: Optional[float] = None


class SmartComparisonResponse(BaseModel):
    """AI智能对比响应"""
    success: bool
    timestamp: str
    companies: List[CompanyComparisonData]
    comparison_table: dict  # 格式化的对比数据表格
    ai_analysis: Optional[str] = None  # AI生成的对比分析
    insights: Optional[List[str]] = None  # 关键洞察
    loading: bool = False  # AI分析是否正在加载


# ==================== API端点 ====================

@router.post(
    "/data",
    response_model=SmartComparisonResponse,
    summary="获取对比数据",
    description="获取多家公司的对比数据（不含AI分析）"
)
async def get_comparison_data(
    request: StockCodesRequest,
    service: Annotated[AnalysisService, Depends(get_service)],
    repo: Annotated[FinanceRepository, Depends(get_repo)]
) -> SmartComparisonResponse:
    """
    获取对比数据

    返回各公司的关键指标数据，用于前端展示对比表格和图表。
    """
    # 获取所有公司的完整分析
    result = service.analyze_companies(request.stock_codes)

    # 提取公司数据
    companies_data = []
    for code in request.stock_codes:
        company_info = repo.get_company_info(code)
        if code in result.get("results", {}):
            company_result = result["results"][code]
            financial = company_result.get("financial", {})
            risk = company_result.get("risk", {})
            tourism = company_result.get("tourism", {})

            # 使用 financial 中已包含的 revenue 和 net_profit
            # financial.details 中已经包含了这些字段（见 financial.py:101-103）
            revenue = financial.get("revenue", 0)
            net_profit = financial.get("net_profit", 0)

            # 调试日志
            logger.info(f"Company {code}: financial keys = {list(financial.keys())[:10]}")
            logger.info(f"Company {code}: revenue = {revenue}, net_profit = {net_profit}")

            companies_data.append(CompanyComparisonData(
                stock_code=code,
                company_name=company_info.get("company_name", ""),
                company_type=company_info.get("company_type", ""),
                health_score=financial.get("health_score"),
                health_level=financial.get("health_level"),
                revenue=revenue,  # 从 financial.details 获取
                revenue_growth=financial.get("growth", {}).get("revenue_growth"),
                net_profit=net_profit,  # 从 financial.details 获取
                roe=financial.get("profitability", {}).get("roe"),
                risk_level=risk.get("risk_level"),
                esg_score=company_result.get("esg_score"),
                recovery_rate=tourism.get("recovery", {}).get("recovery_rate")
            ))

    # 构建对比表格数据
    comparison_table = build_comparison_table(companies_data)

    return SmartComparisonResponse(
        success=True,
        timestamp="",
        companies=companies_data,
        comparison_table=comparison_table,
        ai_analysis=None,
        insights=None,
        loading=False
    )


@router.post(
    "/ai-analysis",
    summary="获取AI对比分析",
    description="基于对比数据生成AI分析报告（异步）"
)
async def get_ai_analysis(
    request: SmartComparisonRequest,
    llm_agent: Annotated[LLMTourismAgent, Depends(get_llm_agent)],
    repo: Annotated[FinanceRepository, Depends(get_repo)]
) -> SmartComparisonResponse:
    """
    获取AI对比分析

    根据选择的公司和维度，调用LLM生成专业的对比分析报告。
    """
    # 获取公司名称
    company_names = []
    for code in request.stock_codes:
        company_info = repo.get_company_info(code)
        if company_info:
            company_names.append(company_info["company_name"])

    # 获取对比数据（调用数据获取逻辑）
    service = get_service()
    service_result = service.analyze_companies(request.stock_codes)

    # 构建对比数据
    comparison_data = build_comparison_data_for_llm(service_result, request.stock_codes, repo)

    # 选择提示词模板
    if request.template == "financial":
        prompt_template = FINANCIAL_COMPARISON_PROMPT
    elif request.template == "comprehensive":
        prompt_template = COMPREHENSIVE_COMPARISON_PROMPT
    elif request.template == "tourism":
        prompt_template = TOURISM_COMPARISON_PROMPT
    else:
        prompt_template = FINANCIAL_COMPARISON_PROMPT

    # 构建完整提示词
    formatted_data = format_comparison_data(company_names, comparison_data)
    prompt = prompt_template.format(
        company_count=len(company_names),
        company_list="、".join(company_names),
        comparison_data=formatted_data
    )

    # 调用LLM生成分析（带重试和降级）
    start_time = datetime.now()
    ai_analysis = None
    max_retries = 2

    for attempt in range(max_retries + 1):
        try:
            logger.info(f"LLM call attempt {attempt + 1}/{max_retries + 1}")
            ai_analysis = llm_agent.chat(prompt)
            duration = (datetime.now() - start_time).total_seconds()
            logger.info(f"LLM call completed in {duration:.2f}s")
            break
        except TimeoutError as e:
            duration = (datetime.now() - start_time).total_seconds()
            logger.warning(f"LLM call timeout after {duration:.2f}s on attempt {attempt + 1}")
            if attempt == max_retries:
                ai_analysis = generate_fallback_analysis(company_names, comparison_data)
                logger.info("Using fallback analysis due to timeout")
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            error_str = str(e).lower()
            logger.error(f"LLM call failed after {duration:.2f}s on attempt {attempt + 1}: {str(e)}")

            # 根据错误类型返回不同响应
            if "api key" in error_str or "unauthorized" in error_str or "401" in error_str:
                return SmartComparisonResponse(
                    success=False,
                    timestamp=datetime.now().isoformat(),
                    companies=[],
                    comparison_table={},
                    ai_analysis="AI服务配置错误，请联系系统管理员检查API密钥配置。",
                    insights=[],
                    loading=False
                )
            elif "quota" in error_str or "limit" in error_str or "429" in error_str:
                return SmartComparisonResponse(
                    success=False,
                    timestamp=datetime.now().isoformat(),
                    companies=[],
                    comparison_table={},
                    ai_analysis="AI服务配额已用完，请稍后重试。",
                    insights=[],
                    loading=False
                )
            elif attempt == max_retries:
                # 最后一次尝试失败，使用降级方案
                ai_analysis = generate_fallback_analysis(company_names, comparison_data)
                logger.info("Using fallback analysis due to error")

    # 提取关键洞察（简化版）
    insights = extract_insights(ai_analysis)

    return SmartComparisonResponse(
        success=True,
        timestamp="",
        companies=[],
        comparison_table={},
        ai_analysis=ai_analysis,
        insights=insights,
        loading=False
    )


# ==================== 辅助函数 ====================

def build_comparison_table(companies_data: List[CompanyComparisonData]) -> dict:
    """构建前端可用的对比表格数据"""
    table = {
        "companies": [c.company_name for c in companies_data],
        "stock_codes": [c.stock_code for c in companies_data],
        "health_score": {
            "values": [c.health_score for c in companies_data],
            "unit": "分"
        },
        "revenue": {
            "values": [round(c.revenue / 100000000, 2) if c.revenue else None for c in companies_data],
            "unit": "亿元"
        },
        "revenue_growth": {
            "values": [round(c.revenue_growth, 2) if c.revenue_growth else None for c in companies_data],
            "unit": "%"
        },
        "net_profit": {
            "values": [round(c.net_profit / 100000000, 2) if c.net_profit else None for c in companies_data],
            "unit": "亿元"
        },
        "roe": {
            "values": [round(c.roe, 2) if c.roe else None for c in companies_data],
            "unit": "%"
        },
        "risk_level": {
            "values": [c.risk_level for c in companies_data],
            "unit": ""
        }
    }
    return table


def build_comparison_data_for_llm(result: dict, stock_codes: List[str], repo) -> dict:
    """构建供LLM使用的对比数据"""
    comparison_data = {}
    rankings = result.get("ranking", {})

    # 健康度排名
    if "by_health_score" in rankings:
        health_ranking = rankings["by_health_score"]
        comparison_data["健康度排名"] = {
            "rankings": [r["stock_code"] for r in health_ranking]
        }

    # 各公司数据
    for code in stock_codes:
        company_info = repo.get_company_info(code)
        if code in result.get("results", {}):
            company_result = result["results"][code]
            financial = company_result.get("financial", {})

            company_name = company_info.get("company_name", code)
            comparison_data[f"{company_name}_健康度"] = f"{financial.get('health_score', 0):.1f}分"
            # 使用 financial 中的 revenue 字段（已在 financial.py 中添加）
            revenue = financial.get("revenue", 0)
            comparison_data[f"{company_name}_营收"] = f"{revenue / 100000000:.2f}亿元" if revenue else "N/A"
            comparison_data[f"{company_name}_营收增长"] = f"{financial.get('growth', {}).get('revenue_growth', 0):.2f}%"

    return comparison_data


def extract_insights(ai_analysis: str) -> List[str]:
    """从AI分析中提取关键洞察"""
    insights = []
    lines = ai_analysis.split("\n")

    for line in lines:
        line = line.strip()
        # 查找关键洞察部分
        if line.startswith("•") or line.startswith("-") or line.startswith("·"):
            insights.append(line.lstrip("•-·").strip())
        elif "洞察" in line or "建议" in line:
            insights.append(line)

    # 如果没有提取到，返回分析的前几句
    if not insights:
        sentences = ai_analysis.split("。")
        insights = [s.strip() + "。" for s in sentences[:3] if s.strip()]

    return insights[:5]  # 最多返回5条


def generate_fallback_analysis(company_names: List[str], comparison_data: dict) -> str:
    """
    生成降级分析（当LLM不可用时）

    基于现有数据生成简单的对比分析，不依赖AI
    """
    analysis = f"# {len(company_names)}家公司对比分析\n\n"
    analysis += "## 总体评价\n"
    analysis += "（AI分析服务暂时不可用，以下为系统自动生成的简要对比）\n\n"

    # 健康度对比
    if "健康度排名" in comparison_data:
        analysis += "## 健康度排名\n"
        rankings = comparison_data["健康度排名"]["rankings"]
        for i, company in enumerate(rankings, 1):
            analysis += f"{i}. {company}\n"
        analysis += "\n"

    # 各公司数据
    for company_name in company_names:
        key_prefix = f"{company_name}_"
        matching_keys = [k for k in comparison_data.keys() if k.startswith(key_prefix)]

        if matching_keys:
            analysis += f"## {company_name}\n"
            for key in matching_keys:
                label = key.replace(key_prefix, "").replace("_", " ").title()
                analysis += f"- {label}: {comparison_data[key]}\n"
            analysis += "\n"

    analysis += "## 建议\n"
    analysis += "- 建议稍后重试获取完整的AI分析报告\n"
    analysis += "- 可以先查看上方的数据对比表格了解详情\n"

    return analysis
