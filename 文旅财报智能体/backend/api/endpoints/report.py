"""
报告生成API端点

提供分析报告生成接口。
"""

from fastapi import APIRouter, Depends
import sys
from pathlib import Path
from typing import Annotated

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.analysis.service import AnalysisService
from api.models import StockCodeRequest, ReportResponse
from api.exceptions import NotFoundException


# 创建全局服务实例
_service: AnalysisService | None = None


def get_service() -> AnalysisService:
    """获取AnalysisService实例"""
    global _service
    if _service is None:
        _service = AnalysisService()
    return _service


router = APIRouter(prefix="/report", tags=["报告生成"])


@router.post(
    "/generate",
    response_model=ReportResponse,
    summary="生成分析报告",
    description="生成公司的文字版综合分析报告"
)
async def generate_report(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)]
) -> ReportResponse:
    """
    生成文字版分析报告

    报告内容包括：
    - 公司基本信息
    - 综合评价（健康度评分、风险等级、疫情恢复率）
    - 财务分析详情
    - 风险评估详情
    """
    try:
        # 先获取全面分析
        full_result = service.analyze_company(request.stock_code)

        if "error" in full_result:
            raise NotFoundException(full_result["error"])

        # 生成文字报告
        report_text = service.generate_report(request.stock_code)

        return ReportResponse(
            report=report_text,
            format="text",
            stock_code=request.stock_code,
            company_name=full_result["company"]["company_name"]
        )
    except (TypeError, KeyError, ValueError) as e:
        # 当数据不完整时返回错误
        raise NotFoundException(
            f"无法生成报告：数据不完整 ({str(e)})"
        )
