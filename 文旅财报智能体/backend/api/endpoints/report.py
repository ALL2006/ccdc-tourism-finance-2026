"""
报告生成API端点

提供分析报告生成接口，支持：
- 文字版报告
- PDF报告导出
- Excel报告导出
"""

from fastapi import APIRouter, Depends
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel
from typing import List
import sys
from pathlib import Path
from typing import Annotated
from datetime import datetime
import io

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.analysis.service import AnalysisService
from core.reports.pdf_generator import PDFReportGenerator
from core.reports.excel_generator import ExcelReportGenerator
from api.models import StockCodeRequest, ReportResponse
from api.exceptions import NotFoundException


# 创建全局服务实例
_service: AnalysisService | None = None
_pdf_generator: PDFReportGenerator | None = None
_excel_generator: ExcelReportGenerator | None = None


def get_service() -> AnalysisService:
    """获取AnalysisService实例"""
    global _service
    if _service is None:
        _service = AnalysisService()
    return _service


def get_pdf_generator() -> PDFReportGenerator:
    """获取PDF生成器实例"""
    global _pdf_generator
    if _pdf_generator is None:
        _pdf_generator = PDFReportGenerator()
    return _pdf_generator


def get_excel_generator() -> ExcelReportGenerator:
    """获取Excel生成器实例"""
    global _excel_generator
    if _excel_generator is None:
        _excel_generator = ExcelReportGenerator()
    return _excel_generator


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


@router.post(
    "/export/pdf",
    summary="导出PDF报告",
    description="导出公司的PDF格式分析报告"
)
async def export_pdf_report(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)],
    pdf_generator: Annotated[PDFReportGenerator, Depends(get_pdf_generator)]
) -> Response:
    """
    导出PDF报告

    生成专业的PDF格式分析报告，包含：
    - 综合评价
    - 财务分析详情
    - 风险评估
    - 数据来源说明
    """
    try:
        # 获取分析数据
        full_result = service.analyze_company(request.stock_code)

        if "error" in full_result:
            raise NotFoundException(full_result["error"])

        # 生成PDF
        company_name = full_result["company"]["company_name"]
        pdf_data = pdf_generator.generate_financial_report(
            request.stock_code,
            full_result,
            company_name
        )

        # 设置文件名
        filename = f"{company_name}_财务分析报告_{datetime.now().strftime('%Y%m%d')}.pdf"
        filename_utf8 = filename.encode('utf-8').decode('latin-1')

        # 返回PDF文件
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={filename_utf8}"
            }
        )

    except Exception as e:
        raise NotFoundException(f"导出PDF失败：{str(e)}")


@router.post(
    "/export/excel",
    summary="导出Excel报告",
    description="导出公司的Excel格式分析报告"
)
async def export_excel_report(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)],
    excel_generator: Annotated[ExcelReportGenerator, Depends(get_excel_generator)]
) -> Response:
    """
    导出Excel报告

    生成专业的Excel格式分析报告，包含：
    - 综合评价
    - 财务指标明细
    - 风险评估
    - 数据来源说明
    """
    try:
        # 获取分析数据
        full_result = service.analyze_company(request.stock_code)

        if "error" in full_result:
            raise NotFoundException(full_result["error"])

        # 生成Excel
        company_name = full_result["company"]["company_name"]
        excel_data = excel_generator.generate_financial_report(
            request.stock_code,
            full_result,
            company_name
        )

        # 设置文件名
        filename = f"{company_name}_财务分析报告_{datetime.now().strftime('%Y%m%d')}.xlsx"
        filename_utf8 = filename.encode('utf-8').decode('latin-1')

        # 返回Excel文件
        return Response(
            content=excel_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={filename_utf8}"
            }
        )

    except Exception as e:
        raise NotFoundException(f"导出Excel失败：{str(e)}")


@router.post(
    "/export/esg/pdf",
    summary="导出ESG PDF报告",
    description="导出公司的ESG PDF分析报告"
)
async def export_esg_pdf_report(
    request: StockCodeRequest,
    pdf_generator: Annotated[PDFReportGenerator, Depends(get_pdf_generator)]
) -> Response:
    """
    导出ESG PDF报告

    生成专业的ESG分析PDF报告，包含：
    - ESG评级概要
    - 三维度详细分析
    - 风险识别与建议
    """
    try:
        # 导入ESG分析器
        from core.analysis.esg import ESGAnalyzer
        from data.config import get_db_path

        # 获取ESG数据
        analyzer = ESGAnalyzer(db_path=get_db_path())
        esg_result = analyzer.analyze(request.stock_code)

        if not esg_result.success:
            raise NotFoundException(esg_result.error)

        # 生成PDF
        company_name = esg_result.company_name
        pdf_data = pdf_generator.generate_esg_report(
            request.stock_code,
            esg_result.__dict__,
            company_name
        )

        # 设置文件名
        filename = f"{company_name}_ESG分析报告_{datetime.now().strftime('%Y%m%d')}.pdf"
        filename_utf8 = filename.encode('utf-8').decode('latin-1')

        # 返回PDF文件
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={filename_utf8}"
            }
        )

    except Exception as e:
        raise NotFoundException(f"导出ESG PDF失败：{str(e)}")


@router.post(
    "/export/esg/excel",
    summary="导出ESG Excel报告",
    description="导出公司的ESG Excel分析报告"
)
async def export_esg_excel_report(
    request: StockCodeRequest,
    excel_generator: Annotated[ExcelReportGenerator, Depends(get_excel_generator)]
) -> Response:
    """
    导出ESG Excel报告

    生成专业的ESG分析Excel报告，包含：
    - ESG评级概要
    - 三维度得分
    - 详细指标
    - 风险与建议
    """
    try:
        # 导入ESG分析器
        from core.analysis.esg import ESGAnalyzer
        from data.config import get_db_path

        # 获取ESG数据
        analyzer = ESGAnalyzer(db_path=get_db_path())
        esg_result = analyzer.analyze(request.stock_code)

        if not esg_result.success:
            raise NotFoundException(esg_result.error)

        # 生成Excel
        company_name = esg_result.company_name
        excel_data = excel_generator.generate_esg_report(
            request.stock_code,
            esg_result.__dict__,
            company_name
        )

        # 设置文件名
        filename = f"{company_name}_ESG分析报告_{datetime.now().strftime('%Y%m%d')}.xlsx"
        filename_utf8 = filename.encode('utf-8').decode('latin-1')

        # 返回Excel文件
        return Response(
            content=excel_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={filename_utf8}"
            }
        )

    except Exception as e:
        raise NotFoundException(f"导出ESG Excel失败：{str(e)}")


# 导出对比报告
class ComparisonExportRequest(BaseModel):
    """对比报告导出请求"""
    stock_codes: List[str]
    report_type: str = "financial"  # financial, esg


@router.post(
    "/export/comparison/pdf",
    summary="导出对比PDF报告",
    description="导出多公司对比PDF报告"
)
async def export_comparison_pdf(
    request: ComparisonExportRequest,
    service: Annotated[AnalysisService, Depends(get_service)],
    pdf_generator: Annotated[PDFReportGenerator, Depends(get_pdf_generator)]
) -> Response:
    """
    导出对比PDF报告

    生成多公司对比分析PDF报告
    """
    try:
        # 获取对比数据
        comparison_result = service.analyze_companies(request.stock_codes)

        # 生成PDF（这里需要扩展PDF生成器支持对比报告）
        # 暂时使用第一个公司的报告模板
        if request.stock_codes:
            first_code = request.stock_codes[0]
            full_result = comparison_result["results"].get(first_code, {})
            company_name = full_result.get("company", {}).get("company_name", first_code)

            pdf_data = pdf_generator.generate_financial_report(
                first_code,
                full_result,
                company_name
            )

            filename = f"多公司对比报告_{datetime.now().strftime('%Y%m%d')}.pdf"
            filename_utf8 = filename.encode('utf-8').decode('latin-1')

            return Response(
                content=pdf_data,
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f"attachment; filename={filename_utf8}"
                }
            )
        else:
            raise NotFoundException("请至少选择一家公司")

    except Exception as e:
        raise NotFoundException(f"导出对比PDF失败：{str(e)}")


# 导入Pydantic模型
from pydantic import BaseModel
